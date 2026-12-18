from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Dict, Any, List
from app.framework.registry import AgentRegistry
from app.framework.llm import token_usage_var
import copy
import logging
import shutil
import os

router = APIRouter(prefix="/playground", tags=["Playground"])

class PlaygroundExecuteRequest(BaseModel):
    agent_name: str
    task: str
    file_path: str = None

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    uploads_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "outputs", "uploads"))
    os.makedirs(uploads_dir, exist_ok=True)
    
    file_path = os.path.join(uploads_dir, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    relative_path = os.path.join("outputs", "uploads", file.filename)
    return {"file_path": relative_path}

@router.get("/agents")
async def list_playground_agents():
    agents = AgentRegistry.get_registered_agents()
    return {"agents": list(agents.keys())}

@router.post("/execute")
async def execute_agent(req: PlaygroundExecuteRequest):
    agent = AgentRegistry.load_dynamically(req.agent_name)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent {req.agent_name} not found")
        
    # Reset token usage context var
    token_usage_var.set({"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    
    task_input = {"task": req.task, "query": req.task}
    if req.file_path:
        task_input["file_path"] = req.file_path
    
    trace = []
    
    # We will manually call the agent methods to capture the trace
    try:
        # Plan
        plan_res = await agent.plan(task_input)
        trace.append({"phase": "plan", "output": copy.deepcopy(plan_res)})
        
        # Execute
        exec_res = await agent.execute(plan_res)
        trace.append({"phase": "execute", "output": copy.deepcopy(exec_res)})
        
        # Validate
        is_valid = await agent.validate(exec_res)
        trace.append({"phase": "validate", "output": is_valid})
        
        if not is_valid:
            exec_res["_validation_failed"] = True
            
        # Report
        report_str = await agent.report(exec_res)
        trace.append({"phase": "report", "output": report_str})
        
        # Determine tools called by inspecting the exec_res
        tools = []
        if "chart_paths" in exec_res:
            tools.append({"name": "data_analyzer", "description": "Loaded and analyzed data"})
        if "dockerfile" in exec_res:
            tools.append({"name": "iac_generator", "description": "Generated infrastructure code"})
        if "pdf_path" in exec_res:
            tools.append({"name": "pdf_exporter", "description": "Exported to PDF"})
        if "sources" in exec_res:
            tools.append({"name": "web_search", "description": "Searched the web"})
        if "tests" in exec_res:
            tools.append({"name": "sandbox", "description": "Executed code in sandbox"})
            
        token_usage = token_usage_var.get()
        
        return {
            "result": report_str,
            "raw_result": exec_res,
            "trace": trace,
            "token_usage": token_usage,
            "tools": tools,
            "valid": is_valid
        }
    except Exception as e:
        logging.error(f"Playground execution error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
