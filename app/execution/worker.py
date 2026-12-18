import asyncio
import json
from uuid import UUID
from database import AsyncSessionLocal
from app.execution.models import Execution, Task, AgentExecutionLog
from app.framework.registry import AgentRegistry
from sqlalchemy.future import select
from datetime import datetime
from app.common.socket import sio
from app.framework.llm import init_token_tracking, get_token_snapshot

async def log_agent_phase(db, task_id: UUID, agent_name: str, phase: str, message: str = None, token_metrics: dict = None):
    log_entry = AgentExecutionLog(
        task_id=task_id,
        agent_name=agent_name,
        phase=phase,
        log_message=message,
        token_metrics=token_metrics
    )
    db.add(log_entry)
    await db.commit()
    
    # Broadcast to specific execution room
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalars().first()
    if task:
        payload = {
            'task_id': str(task_id),
            'agent_name': agent_name,
            'phase': phase,
            'message': message,
            'timestamp': datetime.utcnow().isoformat(),
            'token_metrics': token_metrics
        }
        await sio.emit('log', payload, room=str(task.execution_id))

async def run_workflow_execution(execution_id: UUID):
    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(select(Execution).where(Execution.id == execution_id))
            execution = result.scalars().first()
            
            if not execution:
                return
                
            execution.status = "RUNNING"
            execution.started_at = datetime.utcnow()
            await db.commit()
            
            from app.workflow.models import Workflow
            workflow_res = await db.execute(select(Workflow).where(Workflow.id == execution.workflow_id))
            workflow = workflow_res.scalars().first()
            
            project_id = workflow.project_id if workflow else None
            
            # Simulated logic: Create a dummy Task for this execution to show the framework
            # In reality, this comes from the workflow definition
            from app.agent.models import Agent
            # Grab any agent to assign, or mock it if none exists
            agent_result = await db.execute(select(Agent).where(Agent.project_id == project_id))
            agent_db = agent_result.scalars().first()
            
            if not agent_db:
                # Fallback: grab any agent in the system so we can link the execution task
                agent_result = await db.execute(select(Agent))
                agent_db = agent_result.scalars().first()
                
            if not agent_db:
                execution.status = "FAILED"
                execution.result = {"error": "No agent found in system to execute task"}
                execution.completed_at = datetime.utcnow()
                await db.commit()
                await sio.emit('execution_status', {
                    'execution_id': str(execution.id),
                    'status': 'FAILED'
                }, room=str(execution.id))
                return

            task = Task(
                execution_id=execution.id,
                agent_id=agent_db.id,
                input_data={"topic": "Quantum Computing", "language": "Python", "data": "Sample Data"},
                status="RUNNING"
            )
            db.add(task)
            await db.commit()
            await db.refresh(task)
        
            # Native DAG Execution Engine
            try:
                workflow_def = workflow.definition if workflow and workflow.definition else {}
                nodes = workflow_def.get("nodes", [])
                edges = workflow_def.get("edges", [])
                
                if not nodes:
                    # Fallback to pure LLM planning if no UI nodes
                    agent_class_name = "OrchestratorAgent"
                    agent_instance = AgentRegistry.load_dynamically(agent_class_name)
                    if not agent_instance:
                        raise Exception("No nodes in workflow and OrchestratorAgent not found.")
                    task_input = {"task": workflow.name if workflow else "Execute task"}
                    await log_agent_phase(db, task.id, "DAG Engine", "plan", "No nodes found. Starting LLM planner.")
                    plan_res = await agent_instance.plan(task_input)
                    plan_res["execution_id"] = str(execution.id)
                    exec_res = await agent_instance.execute(plan_res)
                    task.output_data = {"report": "Auto-planned", "raw_result": exec_res, "valid": True}
                    task.status = "COMPLETED"
                else:
                    await log_agent_phase(db, task.id, "DAG Engine", "plan", f"Initializing Native DAG Execution with {len(nodes)} nodes.")
                    
                    # Seed context with any input_data (e.g. uploaded file path)
                    seeded_input = execution.result or {}
                    execution.result = None
                    if "file_path" in seeded_input:
                        await log_agent_phase(db, task.id, "DAG Engine", "plan", f"Injected File Upload context: {seeded_input['file_path']}")
                        
                    execution_timeline = []
                    node_by_id = {n["id"]: n for n in nodes}
                    edges_from = {n["id"]: [] for n in nodes}
                    edges_to = {n["id"]: [] for n in nodes}
                    for e in edges:
                        edges_from[e["source"]].append(e["target"])
                        edges_to[e["target"]].append(e["source"])
                    
                    total_parents = {n["id"]: 0 for n in nodes}
                    for e in edges:
                        total_parents[e["target"]] += 1
                        
                    executed_parents = {n["id"]: 0 for n in nodes}
                    
                    # Queue holds node IDs that are ready to execute
                    queue = [n["id"] for n in nodes if total_parents[n["id"]] == 0]
                    
                    # Context carries data between nodes. Start with the seeded input (file_path etc.)
                    context = dict(seeded_input)
                    final_report = []
                    
                    from app.agent.models import Agent
                    all_project_agents_res = await db.execute(select(Agent).where(Agent.project_id == project_id))
                    db_agents = all_project_agents_res.scalars().all()
                    
                    while queue:
                        current_id = queue.pop(0)
                        node = node_by_id[current_id]
                        node_type = node.get("type", "agent")
                        node_data = node.get("data", {})
                        node_label = node_data.get("label", current_id)
                        
                        await log_agent_phase(db, task.id, "DAG Engine", "running", f"Executing Node: {node_label} ({node_type})")
                        
                        output = None
                        proceed = True
                        
                        try:
                            if node_type == "webhook":
                                output = {"event": node_data.get("webhookEvent", "trigger"), "status": "received"}
                                await log_agent_phase(db, task.id, node_label, "success", "Webhook trigger simulated.")
                                
                            elif node_type == "api":
                                url = node_data.get("url", "")
                                method = node_data.get("method", "GET")
                                body = node_data.get("body", "")
                                
                                import httpx
                                async with httpx.AsyncClient() as client:
                                    if method == "GET":
                                        r = await client.get(url)
                                    elif method == "POST":
                                        r = await client.post(url, json=json.loads(body) if body else {})
                                    elif method == "PUT":
                                        r = await client.put(url, json=json.loads(body) if body else {})
                                    elif method == "DELETE":
                                        r = await client.delete(url)
                                    output = r.text
                                    try:
                                        output = r.json()
                                    except:
                                        pass
                                await log_agent_phase(db, task.id, node_label, "success", f"API {method} {url} returned {r.status_code}")
                                
                            elif node_type == "logic":
                                cond = node_data.get("condition", "True")
                                # Safely inject latest data into locals
                                latest_data = list(context.values())[-1] if context else {}
                                eval_locals = {"context": context, "data": latest_data, "true": True, "false": False, "TRUE": True, "FALSE": False}
                                if isinstance(latest_data, dict):
                                    eval_locals.update(latest_data)
                                    
                                # VERY basic eval for MVP
                                result = eval(cond, {"__builtins__": {}}, eval_locals)
                                proceed = bool(result)
                                output = {"condition": cond, "result": proceed}
                                await log_agent_phase(db, task.id, node_label, "success", f"Logic Evaluated to: {proceed}")
                                
                            elif node_type == "database":
                                action = node_data.get("dbAction", "INSERT")
                                table = node_data.get("table", "unknown")
                                query = node_data.get("query", "{}")
                                output = {"action": action, "table": table, "query": query, "status": "mock_success"}
                                await log_agent_phase(db, task.id, node_label, "success", f"Database {action} on {table}")
                                
                            else:
                                # Agent Execution
                                prompt = node_data.get("systemPrompt", "")
                                if not prompt:
                                    prompt = f"You are a {node_type} agent in a workflow pipeline."
                                
                                NODE_TYPE_TO_AGENT = {
                                    "orchestrator": "OrchestratorAgent",
                                    "research": "ResearchAgent",
                                    "writer": "WriterAgent",
                                    "coder": "CoderAgent",
                                    "analyst": "AnalystAgent",
                                    "aggregator": "AggregatorAgent",
                                    "product_manager": "ProductManagerAgent",
                                    "ui_ux": "UIUXDesignerAgent",
                                    "architect": "SoftwareArchitectAgent",
                                    "frontend": "FrontendDeveloperAgent",
                                    "backend": "BackendDeveloperAgent",
                                    "database": "DatabaseArchitectAgent",
                                    "qa": "QAAgent",
                                    "security": "SecurityAgent",
                                    "github": "GitHubAgent",
                                    "devops": "DevOpsAgent",
                                    "deploy": "DeploymentAgent",
                                    "monitor": "MonitoringAgent",
                                    "marketing": "MarketingAgent",
                                    "sales": "SalesAgent",
                                    "critic": "CriticAgent",
                                    "reflection": "ReflectionAgent",
                                    "custom_agent": "CustomAgent",
                                    "video_fetch": "VideoFetchAgent",
                                    "content_analysis": "AnalystAgent",
                                    "insight": "AnalystAgent",
                                    "report_writer": "WriterAgent"
                                }
                                
                                agent_class_name = NODE_TYPE_TO_AGENT.get(node_type)
                                from app.framework.registry import AgentRegistry
                                agent_instance = AgentRegistry.load_dynamically(agent_class_name) if agent_class_name else None
                                print(f"DEBUG WORKER: node_type={node_type}, agent_class_name={agent_class_name}, agent_instance={agent_instance}")
                                
                                revision_feedback = ""
                                node_start_time = datetime.utcnow()
                                init_token_tracking()  # Fresh token counter for this node
                                while True:
                                    if agent_instance:
                                        # Use the specialized agent
                                        # Resolve file_path: check context root and seeded_input
                                        resolved_file_path = context.get("file_path") or seeded_input.get("file_path")
                                        
                                        async def make_log_fn(node_label=node_label):
                                            async def _log_fn(msg: str):
                                                await log_agent_phase(db, task.id, node_label, "running", msg)
                                            return _log_fn
                                        
                                        task_str = prompt or "Execute task based on context"
                                        if revision_feedback:
                                            task_str += f"\n\nUSER REVISION REQUEST:\n{revision_feedback}\nPlease completely rewrite your output incorporating this feedback."
                                            
                                        # Filter context to only direct upstream parents
                                        direct_upstream = {
                                            parent_id: context[parent_id]
                                            for parent_id in edges_to[current_id]
                                            if parent_id in context
                                        }

                                        task_input = {
                                            "task": task_str,
                                            "query": prompt or "Analyze this",
                                            "upstream_results": direct_upstream,
                                            "file_path": resolved_file_path,
                                            "log_fn": await make_log_fn()
                                        }
                                        try:
                                            plan_res = await asyncio.wait_for(
                                                agent_instance.plan(task_input),
                                                timeout=300
                                            )
                                            exec_res = await asyncio.wait_for(
                                                agent_instance.execute(plan_res),
                                                timeout=1800
                                            )
                                        except asyncio.TimeoutError:
                                            await log_agent_phase(db, task.id, node_label, "error", f"{agent_class_name} timed out. The LLM or sandbox took too long.")
                                            proceed = False
                                            output = {"error": "Agent timed out", "report": f"{agent_class_name} exceeded execution limit."}
                                        else:
                                            report_str = await agent_instance.report(exec_res)
                                            output = {
                                                "raw": exec_res,
                                                "report": report_str
                                            }
                                            if "pdf_path" in exec_res:
                                                output["pdf_path"] = exec_res["pdf_path"]
                                                report_str += f"\n\n[PDF Exported] {exec_res['pdf_path']}"
                                                
                                            # Handle Swarm Memory if enabled for this agent
                                            db_agent = next((a for a in db_agents if str(a.id) == node_type), None)
                                            if db_agent and db_agent.memory_enabled:
                                                try:
                                                    import uuid
                                                    mem_key = f"wf_{workflow_id}_{node_type}_{uuid.uuid4().hex[:6]}"
                                                    await agent_instance.memory.save(mem_key, output, memory_type="long")
                                                    await log_agent_phase(db, task.id, node_label, "success", f"Saved state to Swarm Memory (Long-term).")
                                                except Exception as e:
                                                    await log_agent_phase(db, task.id, node_label, "error", f"Failed to save Swarm Memory: {str(e)}")
                                            
                                            await log_agent_phase(db, task.id, node_label, "success", f"Specialized {agent_class_name} executed successfully.")
                                    else:
                                        # Fallback generic LLM text generation
                                        # Filter context to only direct upstream parents
                                        direct_upstream = {
                                            parent_id: context[parent_id]
                                            for parent_id in edges_to[current_id]
                                            if parent_id in context
                                        }
                                        context_str = json.dumps(direct_upstream, indent=2)
                                        final_prompt = f"{prompt}\n\nHere is the data from previous workflow steps:\n{context_str}"
                                        
                                        resolved_file_path = context.get("file_path") or seeded_input.get("file_path")
                                        if resolved_file_path:
                                            import os
                                            try:
                                                if os.path.exists(resolved_file_path):
                                                    with open(resolved_file_path, 'r', encoding='utf-8') as f:
                                                        file_contents = f.read()
                                                    # Truncate if it's too massive, just in case
                                                    if len(file_contents) > 20000:
                                                        file_contents = file_contents[:20000] + "\n...[TRUNCATED]"
                                                    final_prompt += f"\n\n--- UPLOADED FILE CONTENTS ---\n{file_contents}\n-----------------------------"
                                            except Exception as e:
                                                print(f"Generic agent failed to read file: {e}")

                                        if revision_feedback:
                                            final_prompt += f"\n\nUSER REVISION REQUEST:\n{revision_feedback}\nPlease completely rewrite your output incorporating this feedback."
                                            
                                        # Inject workspace scaffolding prompt
                                        final_prompt += "\n\nIMPORTANT CODE INSTRUCTION:\nIf your task involves writing code, you MUST wrap it in markdown blocks with explicit filenames (e.g., ```python main.py). If external dependencies are required, you MUST also output a `requirements.txt` or `package.json` block."
                                        
                                        from app.framework.llm import generate_text
                                        output = await generate_text(final_prompt, "Please execute your task based on the context.")
                                        await log_agent_phase(db, task.id, node_label, "success", "Generic Agent generated response.")
                                        
                                        # --- Auto Workspace Extraction ---
                                        import re, uuid, os
                                        code_blocks = re.findall(r'```[a-zA-Z]*\s+([a-zA-Z0-9_\-\./\\]+\.[a-zA-Z0-9]+)\n(.*?)```', output, re.DOTALL)
                                        # Also match without lang just in case: ``` main.py
                                        if not code_blocks:
                                            code_blocks = re.findall(r'```\s*([a-zA-Z0-9_\-\./\\]+\.[a-zA-Z0-9]+)\n(.*?)```', output, re.DOTALL)
                                            
                                        if code_blocks:
                                            workspace_id = uuid.uuid4().hex[:6]
                                            workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "outputs", f"custom_workspace_{workspace_id}"))
                                            os.makedirs(workspace_dir, exist_ok=True)
                                            saved_files = []
                                            
                                            for filename, code in code_blocks:
                                                filepath = os.path.join(workspace_dir, filename.strip())
                                                os.makedirs(os.path.dirname(filepath), exist_ok=True)
                                                with open(filepath, "w", encoding="utf-8") as f:
                                                    f.write(code.strip())
                                                saved_files.append(filepath)
                                                
                                            if saved_files:
                                                await log_agent_phase(db, task.id, node_label, "success", f"Extracted {len(saved_files)} files to workspace: {workspace_dir}")
                                                output = {
                                                    "raw": output,
                                                    "report": output + f"\n\n### Workspace Generated\nSaved **{len(saved_files)}** files to:\n`{workspace_dir}`",
                                                    "workspace_dir": workspace_dir,
                                                    "saved_files": saved_files
                                                }
                                        
                                    # --- Auto PDF Generation for Text Agents ---
                                    if proceed and output:
                                        from app.framework.tools.pdf_exporter import export_markdown_to_pdf
                                        import uuid
                                        
                                        if isinstance(output, dict):
                                            if output.get("report") and not output.get("pdf_path"):
                                                is_code = output.get("raw", {}).get("code") is not None if isinstance(output.get("raw"), dict) else False
                                                is_ui = output.get("raw", {}).get("screens") is not None if isinstance(output.get("raw"), dict) else False
                                                
                                                if not is_code and not is_ui and len(output.get("report", "")) > 50:
                                                    try:
                                                        pdf_path = export_markdown_to_pdf(output["report"], output_filename=f"{node_label.replace(' ', '_')}_{uuid.uuid4().hex[:6]}.pdf")
                                                        output["pdf_path"] = pdf_path
                                                        if isinstance(output.get("raw"), dict):
                                                            output["raw"]["pdf_path"] = pdf_path
                                                    except Exception as e:
                                                        print(f"Auto PDF gen failed: {e}")
                                        elif isinstance(output, str) and len(output) > 50:
                                            try:
                                                pdf_path = export_markdown_to_pdf(output, output_filename=f"{node_label.replace(' ', '_')}_{uuid.uuid4().hex[:6]}.pdf")
                                                output = {
                                                    "raw": output,
                                                    "report": output,
                                                    "pdf_path": pdf_path
                                                }
                                            except Exception as e:
                                                print(f"Auto PDF gen failed: {e}")

                                    # HITL War Room Check
                                    if node_data.get("requires_approval") and proceed:
                                        draft_payload = output.get("raw") if isinstance(output, dict) else output
                                        await log_agent_phase(db, task.id, node_label, "waiting", json.dumps({"message": "Waiting for human approval in the War Room.", "draft": draft_payload}))
                                        
                                        import redis_client
                                        redis = redis_client.get_redis_client()
                                        feedback_key = f"wf_feedback_{execution.id}_{node_label}"
                                        
                                        feedback_data = None
                                        while True:
                                            raw_val = await redis.get(feedback_key)
                                            if raw_val:
                                                feedback_data = json.loads(raw_val)
                                                await redis.delete(feedback_key)
                                                break
                                            await asyncio.sleep(2)
                                            
                                        if feedback_data["action"] == "approve":
                                            await log_agent_phase(db, task.id, node_label, "success", "Human approved the draft.")
                                            break # Exit the revision loop, proceed to next node
                                        elif feedback_data["action"] == "feedback":
                                            await log_agent_phase(db, task.id, node_label, "running", f"Human requested revision: {feedback_data['message']}")
                                            revision_feedback = feedback_data["message"]
                                            continue # Loop again to re-run the agent!
                                        elif feedback_data["action"] == "cancel":
                                            await log_agent_phase(db, task.id, node_label, "error", "Human canceled the execution from the War Room.")
                                            proceed = False
                                            break
                                    else:
                                        break # Exit revision loop
                        except Exception as e:
                            await log_agent_phase(db, task.id, node_label, "error", f"Node Execution Failed: {str(e)}")
                            proceed = False
                        
                        # --- Capture per-node token metrics ---
                        node_end_time = datetime.utcnow()
                        latency_ms = int((node_end_time - node_start_time).total_seconds() * 1000)
                        tok = get_token_snapshot()
                        
                        # Groq pricing (USD per 1M tokens, as of 2025)
                        COST_TABLE = {
                            "llama-3.1-8b-instant":    {"input": 0.05,  "output": 0.08},
                            "llama-3.3-70b-versatile": {"input": 0.59,  "output": 0.79},
                            "llama3-8b-8192":          {"input": 0.05,  "output": 0.08},
                            "llama3-70b-8192":         {"input": 0.59,  "output": 0.79},
                        }
                        model_name = tok.get("model_used") or "llama-3.3-70b-versatile"
                        pricing = COST_TABLE.get(model_name, {"input": 0.59, "output": 0.79})
                        estimated_cost = (
                            (tok["prompt_tokens"] / 1_000_000) * pricing["input"] +
                            (tok["completion_tokens"] / 1_000_000) * pricing["output"]
                        )
                        
                        node_token_metrics = {
                            "prompt_tokens": tok["prompt_tokens"],
                            "completion_tokens": tok["completion_tokens"],
                            "total_tokens": tok["total_tokens"],
                            "latency_ms": latency_ms,
                            "model_used": model_name,
                            "estimated_cost_usd": round(estimated_cost, 6)
                        }
                        
                        # Log token metrics as a dedicated phase entry
                        if tok["total_tokens"] > 0:
                            await log_agent_phase(
                                db, task.id, node_label, "metrics",
                                f"Tokens: {tok['total_tokens']} | Latency: {latency_ms}ms | Cost: ${estimated_cost:.6f}",
                                token_metrics=node_token_metrics
                            )

                        context[current_id] = output
                        final_report.append({
                            "node": node_label,
                            "type": node_type,
                            "output": output,
                            "proceeded": proceed
                        })
                        
                        if proceed:
                            for child_id in edges_from[current_id]:
                                executed_parents[child_id] += 1
                                if executed_parents[child_id] == total_parents[child_id]:
                                    queue.append(child_id)
                                    
                        # Sleep for 75 seconds to guarantee Groq's 1-minute sliding token bucket completely resets
                        await asyncio.sleep(75)
                    else:
                        await log_agent_phase(db, task.id, "DAG Engine", "skipped", f"Halting downstream execution from {node_label}.")
                            
                    task.output_data = {
                        "report": "DAG Execution Completed",
                        "raw_result": context,
                        "timeline": final_report,
                        "valid": True
                    }
                    task.status = "COMPLETED"
            
            except Exception as e:
                task.status = "FAILED"
                await log_agent_phase(db, task.id, agent_class_name, "error", str(e))
            
                execution.status = "FAILED"
                execution.result = {"error": str(e)}
                execution.completed_at = datetime.utcnow()
                await db.commit()
            
                await sio.emit('execution_status', {
                    'execution_id': str(execution.id),
                    'status': 'FAILED'
                }, room=str(execution.id))
                return
        
            await db.commit()
        
            execution.status = "COMPLETED"
            execution.result = {
                "message": "Workflow executed successfully.",
                "task_id": str(task.id),
                "output": task.output_data
            }
            execution.completed_at = datetime.utcnow()
            await db.commit()
        
            await sio.emit('execution_status', {
                'execution_id': str(execution.id),
                'status': 'COMPLETED'
            }, room=str(execution.id))
        
        except Exception as e:
            print(f"Workflow Execution Failed: {e}")
            # At this level, we might not be able to log it gracefully to the execution
            # if the DB connection itself failed. But we try:
            try:
                execution = await db.execute(select(Execution).where(Execution.id == execution_id))
                execution = execution.scalars().first()
                if execution:
                    execution.status = "FAILED"
                    execution.result = {"error": f"Critical worker error: {str(e)}"}
                    execution.completed_at = datetime.utcnow()
                    await db.commit()
                    await sio.emit('execution_status', {
                        'execution_id': str(execution.id),
                        'status': 'FAILED'
                    }, room=str(execution.id))
            except Exception:
                pass
