import os
import re
import uuid
import json
import asyncio
import subprocess
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, status, BackgroundTasks, HTTPException
from pydantic import BaseModel
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db, AsyncSessionLocal
from app.auth.models import User, Project
from app.workspace.models import Deployment
from app.common.dependencies import get_current_user
from app.framework.llm import generate_text
from app.common.socket import sio
from sqlalchemy.future import select

router = APIRouter(prefix="/swarm", tags=["Agent Swarms"])

SYSTEM_AGENTS_PROMPTS = {
    'sys-orchestrator': 'You are the orchestrator. You plan out massive workflows based on the user request. Break tasks down into steps.',
    'sys-product-manager': 'You are a Product Manager. You define project scope, goals, and user stories clearly.',
    'sys-research': 'You are a Research Agent. Find facts, analyze data, and summarize your findings clearly.',
    'sys-analyst': 'You are an Analyst Agent. You analyze data, discover insights, and generate KPIs and metrics.',
    'sys-coder': 'You are a Coder Agent. Write highly optimized, well-documented code.',
    'sys-security': 'You are a Security Agent. You audit code and infrastructure for vulnerabilities and ensure strict security protocols.',
    'sys-qa': 'You are a QA Agent. You write test cases, perform quality assurance, and ensure the product is bug-free.',
    'sys-devops': 'You are a DevOps Agent. You design CI/CD pipelines and manage cloud infrastructure deployments.',
    'sys-ui': 'You are a UI Agent. You design beautiful, accessible, and responsive user interfaces.',
    'sys-marketing': 'You are a Marketing Agent. You develop go-to-market strategies and craft compelling promotional copy.',
    'sys-writer': 'You are a Writer Agent. Draft high-quality, engaging content.',
    'sys-aggregator': 'You are an Aggregator Agent. You compile outputs from multiple sources into a single, cohesive final report.'
}

SYSTEM_AGENTS_NAMES = {
    'sys-orchestrator': 'Orchestrator',
    'sys-product-manager': 'Product Manager',
    'sys-research': 'Research Agent',
    'sys-analyst': 'Analyst Agent',
    'sys-coder': 'Coder Agent',
    'sys-security': 'Security Agent',
    'sys-qa': 'QA Agent',
    'sys-devops': 'DevOps Agent',
    'sys-ui': 'UI Agent',
    'sys-marketing': 'Marketing Agent',
    'sys-writer': 'Writer Agent',
    'sys-aggregator': 'Aggregator Agent'
}

active_swarm_inputs: Dict[str, asyncio.Event] = {}
swarm_inputs_payload: Dict[str, Dict[str, Any]] = {}

@sio.on('swarm_input_response')
async def handle_swarm_input_response(sid, data: dict):
    print(f"[Socket.IO] Received human feedback for swarm: {data}")
    swarm_id = data.get("swarm_id")
    if swarm_id in active_swarm_inputs:
        swarm_inputs_payload[swarm_id] = {
            "action": data.get("action"),  # "approve" | "steer" | "abort"
            "feedback": data.get("feedback", "")
        }
        active_swarm_inputs[swarm_id].set()

class SwarmExecuteRequest(BaseModel):
    project_id: UUID
    task: str
    agent_ids: List[str]
    topology: str # sequential, round-robin, hierarchical
    steerable_gateways: bool = False

def extract_and_save_code_files(workspace_dir: str, text: str) -> List[str]:
    # Match any code block: ```lang [optional header details]\n...code...```
    pattern = r"```([a-zA-Z0-9_\-\.]+)([^\n]*)\n([\s\S]*?)```"
    matches = re.findall(pattern, text)
    saved_files = []
    
    for lang, header, code in matches:
        header = header.strip()
        filename = None
        
        # 1. Try to find filename in header
        header_match = re.search(r"(?:filename=)?([a-zA-Z0-9_\-\.\/]+)", header)
        if header_match:
            filename = header_match.group(1)
            
        # 2. If not found in header, check first few lines of code content for commented filename:
        # # filename=path/to/file or // filename=path/to/file
        if not filename:
            lines = code.split("\n")
            if len(lines) > 0:
                first_line = lines[0].strip()
                comment_match = re.search(r"(?:#|//)\s*(?:filename=)?([a-zA-Z0-9_\-\.\/]+)", first_line)
                if comment_match:
                    filename = comment_match.group(1)
                    code = "\n".join(lines[1:])
                elif len(lines) > 1:
                    second_line = lines[1].strip()
                    comment_match2 = re.search(r"(?:#|//)\s*(?:filename=)?([a-zA-Z0-9_\-\.\/]+)", second_line)
                    if comment_match2:
                        filename = comment_match2.group(1)
                        lines.pop(1)
                        code = "\n".join(lines)
        
        if not filename:
            # Fallback to generating a unique filename based on language
            ext = language if language else "txt"
            if language == "python": ext = "py"
            elif language == "javascript": ext = "js"
            elif language == "typescript": ext = "ts"
            elif language in ["yaml", "yml"]: ext = "yml"
            import uuid
            filename = f"generated_{uuid.uuid4().hex[:8]}.{ext}"
            
        clean_path = filename.replace("\\", "/")
        parts = [p for p in clean_path.split("/") if p and p != ".."]
        if not parts:
            filename = f"generated_{uuid.uuid4().hex[:8]}.txt"
            parts = [filename]
            
        safe_path = os.path.abspath(os.path.join(workspace_dir, *parts))
        if not safe_path.startswith(os.path.abspath(workspace_dir)):
            continue
            
        try:
            os.makedirs(os.path.dirname(safe_path), exist_ok=True)
            with open(safe_path, "w", encoding="utf-8") as f:
                f.write(code.strip())
            saved_files.append(filename)
            
            # Commit to Git
            if os.path.exists(os.path.join(workspace_dir, ".git")):
                try:
                    subprocess.run(["git", "add", "."], cwd=workspace_dir, capture_output=True)
                    subprocess.run(["git", "commit", "-m", f"Auto-commit {filename} via Swarm Agent"], cwd=workspace_dir, capture_output=True)
                except Exception:
                    pass
        except Exception as e:
            print(f"[Swarm Exporter] Failed to save {filename}: {e}")
            
    return saved_files

async def get_workspace_dir(project_id: UUID, db: AsyncSession) -> str:
    dep_res = await db.execute(
        select(Deployment)
        .where(Deployment.project_id == project_id)
        .order_by(Deployment.created_at.desc())
    )
    deployment = dep_res.scalars().first()
    
    if deployment and deployment.repository_url:
        url = deployment.repository_url
        if url.startswith("file:///"):
            workspace_dir = url[8:]
        elif url.startswith("file://"):
            workspace_dir = url[7:]
        else:
            workspace_dir = url
        workspace_dir = os.path.abspath(workspace_dir)
        os.makedirs(workspace_dir, exist_ok=True)
    else:
        short_id = project_id.hex[:8]
        workspace_dir = os.path.abspath(os.path.join("outputs", "workspaces", short_id))
        os.makedirs(workspace_dir, exist_ok=True)
        
        # Git init
        try:
            subprocess.run(["git", "init"], cwd=workspace_dir, capture_output=True)
        except Exception:
            pass
            
        # Create deployment record
        workspace_dir_url = "file:///" + workspace_dir.replace('\\', '/')
        deployment = Deployment(
            project_id=project_id,
            provider="local",
            frontend_url="http://localhost:3001",
            backend_url="http://localhost:8001",
            admin_url="http://localhost:3001/admin",
            repository_url=workspace_dir_url,
            status="SUCCESS",
            logs="Workspace initialized via Swarm."
        )
        db.add(deployment)
        await db.commit()
        await db.refresh(deployment)
        
    return workspace_dir

async def run_swarm_collaboration(swarm_id: str, project_id: UUID, task: str, agent_ids: List[str], topology: str, steerable_gateways: bool = False):
    async with AsyncSessionLocal() as db:
        try:
            # 1. Resolve workspace
            workspace_dir = await get_workspace_dir(project_id, db)
            
            # List files in workspace
            files_list = []
            for root, _, files in os.walk(workspace_dir):
                for file in files:
                    if file in ("package-lock.json", "poetry.lock", "db.sqlite3"):
                        continue
                    rel_path = os.path.relpath(os.path.join(root, file), workspace_dir).replace("\\", "/")
                    if any(x in rel_path for x in ("node_modules", ".next", "__pycache__", "venv", ".git", ".vscode")):
                        continue
                    files_list.append(rel_path)
            workspace_summary = ", ".join(files_list[:30]) if files_list else "No files yet"
            
            # 2. Get agent names and prompts
            agents_info = []
            for a_id in agent_ids:
                if a_id in SYSTEM_AGENTS_PROMPTS:
                    agents_info.append({
                        "id": a_id,
                        "name": SYSTEM_AGENTS_NAMES[a_id],
                        "prompt": SYSTEM_AGENTS_PROMPTS[a_id]
                    })
                else:
                    # Look up custom agent in DB
                    try:
                        from app.agent.models import Agent
                        res = await db.execute(select(Agent).where(Agent.id == UUID(a_id)))
                        db_agent = res.scalars().first()
                        if db_agent:
                            agents_info.append({
                                "id": a_id,
                                "name": db_agent.name,
                                "prompt": db_agent.system_prompt
                            })
                    except Exception:
                        # Fallback
                        agents_info.append({
                            "id": a_id,
                            "name": f"Agent {a_id[:4]}",
                            "prompt": "You are a helpful AI specialist."
                        })
            
            if not agents_info:
                # Add a coder fallback
                agents_info = [{"id": "sys-coder", "name": "Coder Agent", "prompt": SYSTEM_AGENTS_PROMPTS["sys-coder"]}]

            history = []
            
            # Helper to run an agent and yield output
            async def run_agent(agent_data: Dict[str, Any], instructions: str) -> str:
                # Notify frontend agent is active
                await sio.emit("swarm_status", {
                    "swarm_id": swarm_id,
                    "active_agent_id": agent_data["id"],
                    "phase": "THINKING",
                    "log": f"{agent_data['name']} is planning..."
                })
                await asyncio.sleep(1) # Visual pacing
                
                # Determine if this agent should write code
                is_non_coding = False
                non_coding_ids = {'sys-product-manager', 'sys-research', 'sys-analyst', 'sys-marketing', 'sys-writer', 'sys-aggregator', 'sys-orchestrator'}
                name_lower = agent_data['name'].lower()
                
                if agent_data['id'] in non_coding_ids:
                    is_non_coding = True
                elif any(word in name_lower for word in ['poet', 'writer', 'manager', 'researcher', 'analyst', 'orchestrator', 'planner']):
                    is_non_coding = True

                if is_non_coding:
                    rules = """1. Focus on achieving the goal ONLY through your specific role.
2. STRICT ROLE ADHERENCE: You are a non-coding specialist. Do NOT write code blocks, do not implement application logic, and do not perform tasks outside your defined domain. Provide your insights, prose, poetry, or plans in plain text or standard markdown.
3. Trust that the other agents in the swarm will handle their respective parts of the project."""
                else:
                    rules = """1. Focus on achieving the goal ONLY through your specific role.
2. STRICT ROLE ADHERENCE: Only write code that falls exactly within your specific domain. For example, if you are a UI Agent, ONLY write UI components/styling and leave the backend/logic to the Coder Agent. Do NOT overstep into other agents' responsibilities.
3. If you are writing or changing code, you MUST format it as a code block specifying the filename in the header line, e.g.:
```python filename=path/to/file.py
# code here
```
This is critical so the platform can automatically write your changes to the workspace repository!
4. ALWAYS specify the filename as a relative path from the workspace root (e.g. `filename=hello.py` or `filename=src/hello.py`). NEVER include absolute path prefixes or drive letters."""

                system_prompt = f"""{agent_data['prompt']}
You are collaborating in an AI Swarm on project workspace: `{workspace_dir}`.
Current files in workspace: [{workspace_summary}].

Collaboration Rules:
{rules}
"""
                response = await generate_text(system_prompt, instructions)
                
                if not is_non_coding:
                    # Scan and save files
                    await sio.emit("swarm_status", {
                        "swarm_id": swarm_id,
                        "active_agent_id": agent_data["id"],
                        "phase": "WRITING",
                        "log": f"{agent_data['name']} is writing code..."
                    })
                    saved_files = extract_and_save_code_files(workspace_dir, response)
                else:
                    saved_files = []
                
                # Emit result
                msg_id = str(uuid.uuid4())
                payload = {
                    "id": msg_id,
                    "swarm_id": swarm_id,
                    "agent_id": agent_data["id"],
                    "agent_name": agent_data["name"],
                    "message": response,
                    "saved_files": saved_files,
                    "timestamp": asyncio.get_event_loop().time()
                }
                
                history.append(payload)
                await sio.emit("swarm_log", payload)
                return response

            # Helper to request human steering input
            async def request_human_gateway(agent_name: str, last_response: str) -> tuple[str, str]:
                if not steerable_gateways:
                    return "approve", ""
                
                print(f"[Swarm Gateway] Pausing swarm {swarm_id} for user review of {agent_name}...")
                
                # Create and register the event
                event = asyncio.Event()
                active_swarm_inputs[swarm_id] = event
                
                # Emit status to update the UI phase to PAUSED
                await sio.emit("swarm_status", {
                    "swarm_id": swarm_id,
                    "active_agent_id": None,
                    "phase": "PAUSED",
                    "log": f"Swarm paused. Waiting for human approval on {agent_name}'s output..."
                })
                
                # Emit input request payload
                await sio.emit("swarm_input_required", {
                    "swarm_id": swarm_id,
                    "agent_name": agent_name,
                    "last_response": last_response
                })
                
                # Wait for user action
                await event.wait()
                
                # Retrieve payload
                payload = swarm_inputs_payload.pop(swarm_id, {})
                active_swarm_inputs.pop(swarm_id, None)
                
                action = payload.get("action", "approve")
                feedback = payload.get("feedback", "")
                
                print(f"[Swarm Gateway] Swarm {swarm_id} resumed with action: {action}")
                
                if action == "abort":
                    raise Exception("Swarm execution aborted by user.")
                
                return action, feedback

            # Helper to manage agent steering loop
            async def run_agent_steerable(agent_data: Dict[str, Any], initial_instructions: str) -> str:
                instructions = initial_instructions
                while True:
                    response = await run_agent(agent_data, instructions)
                    
                    # Call human gate
                    action, feedback = await request_human_gateway(agent_data["name"], response)
                    
                    if action == "steer":
                        # Append steering feedback to instructions and run again
                        instructions = f"""{initial_instructions}
                        
[Human Steering Feedback]:
The user reviewed your output and gave the following feedback/corrections:
{feedback}

Please revise your response (and regenerate any code blocks with filenames if changes are needed) according to this feedback."""
                        # Inform the UI we are steering
                        await sio.emit("swarm_status", {
                            "swarm_id": swarm_id,
                            "active_agent_id": agent_data["id"],
                            "phase": "THINKING",
                            "log": f"Applying steering feedback to {agent_data['name']}..."
                        })
                        await asyncio.sleep(1)
                        continue
                    else:
                        return response

            # 3. Execution Topology Loop
            if topology == "round-robin":
                # Roundtable
                rounds = 2
                chat_context = f"Goal: {task}\n\nRoundtable collaborative session start.\n"
                for r in range(rounds):
                    for agent in agents_info:
                        await run_agent_steerable(agent, f"{chat_context}\nRound {r+1} - Please provide your thoughts, code, or reviews based on the discussion so far.")
                        # Build history context
                        chat_context = f"Goal: {task}\n\nCollaboration Thread:\n"
                        for h in history:
                            chat_context += f"[{h['agent_name']}]: {h['message']}\n\n"
            
            elif topology == "hierarchical":
                # Orchestrator-led
                orchestrator = agents_info[0]
                specialists = agents_info[1:]
                
                # Step 1: Planning
                plan_prompt = f"Goal: {task}\n\nPlease create a step-by-step design plan and assign tasks to the specialists: {', '.join([s['name'] for s in specialists])}."
                plan = await run_agent_steerable(orchestrator, plan_prompt)
                
                # Step 2: Specialists execute
                for spec in specialists:
                    spec_prompt = f"Goal: {task}\n\nOrchestrator's Plan:\n{plan}\n\nExecute your assigned part of this plan. Write code files if necessary using filename headers."
                    await run_agent_steerable(spec, spec_prompt)
                    
                # Step 3: Orchestrator final review
                review_context = f"Goal: {task}\n\nHere is what the team generated:\n"
                for h in history[1:]:
                    review_context += f"[{h['agent_name']}]: {h['message']}\n\n"
                review_context += "Please provide a final review summary of the files written and project status."
                await run_agent_steerable(orchestrator, review_context)

            else: # sequential
                # PM -> Coder -> QA -> etc.
                chat_context = f"Goal: {task}\n"
                for idx, agent in enumerate(agents_info):
                    if idx > 0:
                        chat_context = f"Goal: {task}\n\nHere is the work done by previous agents:\n"
                        for h in history:
                            chat_context += f"[{h['agent_name']}]: {h['message']}\n\n"
                        chat_context += "Continue the next step in the pipeline."
                    await run_agent_steerable(agent, chat_context)

            # 4. Swarm finished
            await sio.emit("swarm_status", {
                "swarm_id": swarm_id,
                "active_agent_id": None,
                "phase": "COMPLETED",
                "log": "Swarm collaboration completed successfully!"
            })
            
            # Save history to outputs/swarms/{swarm_id}.json
            swarms_dir = os.path.abspath(os.path.join("outputs", "swarms"))
            os.makedirs(swarms_dir, exist_ok=True)
            with open(os.path.join(swarms_dir, f"{swarm_id}.json"), "w", encoding="utf-8") as f:
                json.dump({
                    "swarm_id": swarm_id,
                    "project_id": str(project_id),
                    "task": task,
                    "topology": topology,
                    "history": history
                }, f, indent=2)

        except Exception as e:
            print(f"[Swarm Execution Error]: {e}")
            # Ensure the event is set to avoid dangling hangs
            if swarm_id in active_swarm_inputs:
                active_swarm_inputs[swarm_id].set()
            await sio.emit("swarm_status", {
                "swarm_id": swarm_id,
                "active_agent_id": None,
                "phase": "FAILED",
                "log": f"Swarm failed: {str(e)}"
            })

@router.post("/execute")
async def execute_swarm(
    req: SwarmExecuteRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    swarm_id = str(uuid.uuid4())
    background_tasks.add_task(
        run_swarm_collaboration,
        swarm_id,
        req.project_id,
        req.task,
        req.agent_ids,
        req.topology,
        req.steerable_gateways
    )
    return {"swarm_id": swarm_id}

@router.get("/{swarm_id}/history")
async def get_swarm_history(swarm_id: str, current_user: User = Depends(get_current_user)):
    file_path = os.path.abspath(os.path.join("outputs", "swarms", f"{swarm_id}.json"))
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Swarm history not found")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{swarm_id}/download")
async def download_swarm_workspace(swarm_id: str, db: AsyncSession = Depends(get_db)):
    import tempfile
    import zipfile
    from fastapi.responses import FileResponse
    from uuid import UUID
    
    workspace_dir = None
    
    # Check if this swarm was tied to a project by reading its history
    swarm_history_dir = os.path.abspath(os.path.join("outputs", "swarms"))
    file_path = os.path.join(swarm_history_dir, f"{swarm_id}.json")
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            project_id_str = data.get("project_id")
            if project_id_str:
                try:
                    pid = UUID(project_id_str)
                    workspace_dir = await get_workspace_dir(pid, db)
                except Exception as e:
                    import logging
                    logging.error(f"Failed to get workspace_dir: {e}")
                    pass
    
    # Fallback to isolated swarm workspace
    if not workspace_dir:
        workspace_dir = os.path.abspath(os.path.join("outputs", "workspaces", swarm_id[:8]))
    
    if not os.path.exists(workspace_dir):
        raise HTTPException(status_code=404, detail="Workspace directory not found")
        
    # Collect specific files generated during this swarm run
    target_files = set()
    if 'data' in locals() and isinstance(data, dict):
        history = data.get("history", [])
        for h in history:
            for sf in h.get("saved_files", []):
                target_files.add(sf)
                
    temp_zip = tempfile.NamedTemporaryFile(delete=False, suffix='.zip')
    temp_zip.close()
    
    with zipfile.ZipFile(temp_zip.name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        if target_files:
            # Only zip the files specifically generated in this swarm run
            for rel_path in target_files:
                file_path = os.path.join(workspace_dir, rel_path)
                if os.path.exists(file_path):
                    zipf.write(file_path, rel_path)
        else:
            # Fallback: zip everything
            for root, _, files in os.walk(workspace_dir):
                for file in files:
                    if file in (".git", "node_modules", "__pycache__", "venv"):
                        continue
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, workspace_dir)
                    if any(x in rel_path for x in ["node_modules", ".git", "__pycache__"]):
                        continue
                    zipf.write(file_path, rel_path)
                
    return FileResponse(
        path=temp_zip.name,
        filename=f"nexus_swarm_{swarm_id[:8]}.zip",
        media_type='application/zip'
    )

@router.delete("/{swarm_id}")
async def delete_swarm_history(swarm_id: str, current_user: User = Depends(get_current_user)):
    file_path = os.path.abspath(os.path.join("outputs", "swarms", f"{swarm_id}.json"))
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Swarm history not found")
    try:
        os.remove(file_path)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/project/{project_id}/runs")
async def get_project_swarm_runs(project_id: UUID, current_user: User = Depends(get_current_user)):
    swarms_dir = os.path.abspath(os.path.join("outputs", "swarms"))
    if not os.path.exists(swarms_dir):
        return []
        
    runs = []
    for filename in os.listdir(swarms_dir):
        if filename.endswith(".json"):
            file_path = os.path.join(swarms_dir, filename)
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if data.get("project_id") == str(project_id):
                        # Calculate some metadata
                        history = data.get("history", [])
                        agents_used = list(set([h.get("agent_name") for h in history]))
                        runs.append({
                            "swarm_id": data.get("swarm_id"),
                            "task": data.get("task"),
                            "topology": data.get("topology"),
                            "agents": agents_used,
                            "messages_count": len(history),
                            # Use file modified time as a rough timestamp
                            "created_at": os.path.getmtime(file_path) * 1000 
                        })
            except Exception:
                continue
                
    # Sort by created_at descending
    runs.sort(key=lambda x: x["created_at"], reverse=True)
    return runs
