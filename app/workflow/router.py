import uuid
from typing import List
from fastapi import APIRouter, Depends, status, Request, BackgroundTasks, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database import get_db
from app.workflow import schemas, service
from app.auth.models import User
from app.common.dependencies import get_current_user

router = APIRouter(prefix="/workflows", tags=["Workflows"])

@router.post("", response_model=schemas.WorkflowResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=schemas.WorkflowResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def create_workflow(workflow_in: schemas.WorkflowCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.create_workflow(db, workflow_in)

@router.get("/templates")
async def get_templates(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    from app.workflow.templates_data import WORKFLOW_TEMPLATES
    
    # Fetch user custom templates
    custom_templates = await service.get_user_custom_templates(db, current_user.id)
    
    # Format custom templates to match the static template structure
    formatted_custom = []
    for ct in custom_templates:
        formatted_custom.append({
            "id": str(ct.id),
            "name": ct.name,
            "description": ct.description,
            "category": "Custom",
            "icon": "User",
            "definition": ct.definition,
            "is_custom": True
        })
        
    all_templates = WORKFLOW_TEMPLATES + formatted_custom
    return {"templates": all_templates}

@router.post("/custom-templates", response_model=schemas.CustomTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_custom_template(template_in: schemas.CustomTemplateCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.create_custom_template(db, template_in, current_user.id)

@router.put("/custom-templates/{template_id}", response_model=schemas.CustomTemplateResponse)
async def update_custom_template(template_id: uuid.UUID, template_in: schemas.CustomTemplateUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.update_custom_template(db, template_id, template_in, current_user.id)

@router.delete("/custom-templates/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_custom_template(template_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    await service.delete_custom_template(db, template_id, current_user.id)
    return None

@router.post("/scheduler/stop-all", status_code=status.HTTP_200_OK)
async def stop_all_scheduler_jobs(current_user: User = Depends(get_current_user)):
    from app.workflow.scheduler import scheduler
    for job in scheduler.get_jobs():
        scheduler.remove_job(job.id)
    return {"message": "All scheduled jobs have been forcefully stopped."}


@router.get("/project/{project_id}", response_model=List[schemas.WorkflowResponse])
async def list_project_workflows(project_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.get_project_workflows(db, project_id)

@router.get("/{workflow_id}", response_model=schemas.WorkflowResponse)
async def get_workflow(workflow_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.get_workflow(db, workflow_id)

@router.post("/{workflow_id}/webhook/generate", response_model=schemas.WorkflowResponse)
async def generate_webhook(workflow_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    from app.workflow.models import Workflow
    workflow = await service.get_workflow(db, workflow_id)
    workflow.webhook_secret = uuid.uuid4().hex
    workflow.webhook_enabled = True
    await db.commit()
    await db.refresh(workflow)
    return workflow

@router.post("/trigger/{webhook_secret}")
async def trigger_workflow_via_webhook(webhook_secret: str, request: Request, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    from app.workflow.models import Workflow
    from app.execution import service as exec_service
    from app.execution.schemas import ExecutionCreate
    from app.execution import worker
    import asyncio
    
    result = await db.execute(select(Workflow).where(Workflow.webhook_secret == webhook_secret, Workflow.webhook_enabled == True))
    workflow = result.scalars().first()
    
    if not workflow:
        from fastapi import HTTPException
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Webhook not found or disabled")
        
    try:
        input_data = await request.json()
    except Exception:
        input_data = {}
        
    execution_in = ExecutionCreate(
        workflow_id=workflow.id,
        input_data=input_data
    )
    execution = await exec_service.create_execution(db, execution_in)
    
    background_tasks.add_task(worker.run_workflow_execution, execution.id)
    
    return {"status": "triggered", "execution_id": execution.id}

@router.put("/{workflow_id}", response_model=schemas.WorkflowResponse)
async def update_workflow(workflow_id: uuid.UUID, workflow_in: schemas.WorkflowUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.update_workflow(db, workflow_id, workflow_in)

@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workflow(workflow_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    await service.delete_workflow(db, workflow_id)
    return None

@router.get("/execution/{session_id}")
async def get_execution_status(session_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Live monitoring from Redis or DB history."""
    import json
    from redis_client import get_redis_client
    redis = get_redis_client()
    
    # Try live Redis first
    live_state = await redis.get(session_id)
    if live_state:
        return {"status": "RUNNING", "dag_state": json.loads(live_state)}
        
    # Fallback to DB history
    try:
        history = await service.get_workflow_execution(db, session_id)
        return {"status": history["final_status"], "dag_state": history["dag_state"]}
    except Exception:
        return {"status": "NOT_FOUND", "message": "Workflow execution not found in Redis or Database."}

@router.get("/outputs/pdfs")
async def list_output_pdfs(current_user: User = Depends(get_current_user)):
    """List all PDF files generated in the outputs directory."""
    import os
    outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "outputs"))
    pdfs = []
    
    if not os.path.exists(outputs_dir):
        return {"pdfs": []}
    
    for root, dirs, files in os.walk(outputs_dir):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for fname in files:
            if fname.lower().endswith('.pdf'):
                full_path = os.path.join(root, fname)
                rel_path = os.path.relpath(full_path, os.path.dirname(outputs_dir)).replace("\\", "/")
                stat = os.stat(full_path)
                pdfs.append({
                    "name": fname,
                    "path": rel_path,
                    "url": f"http://localhost:8000/{rel_path}",
                    "size": stat.st_size,
                    "modified": stat.st_mtime
                })
    
    pdfs.sort(key=lambda x: x["modified"], reverse=True)
    return {"pdfs": pdfs}

@router.get("/{workflow_id}/outputs")
async def list_workflow_outputs(workflow_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """List all PDFs generated by executions of a specific workflow, and the latest execution timeline."""
    import os, json as _json
    from app.execution.models import Execution

    # Fetch all completed executions for this workflow
    result = await db.execute(
        select(Execution)
        .where(Execution.workflow_id == workflow_id, Execution.status == "COMPLETED")
        .order_by(Execution.created_at.desc())
    )
    executions = result.scalars().all()

    pdfs = []
    seen_paths = set()
    latest_timeline = []

    if executions:
        # Extract the timeline from the very last execution
        try:
            last_res = _json.loads(executions[0].result) if isinstance(executions[0].result, str) else executions[0].result
            if last_res and isinstance(last_res, dict):
                latest_timeline = last_res.get("output", {}).get("timeline", [])
        except Exception:
            pass

    for execution in executions:
        if not execution.result:
            continue
        try:
            result_data = _json.loads(execution.result) if isinstance(execution.result, str) else execution.result
        except Exception:
            continue

        # Recursively find all pdf_path keys in the result
        def find_pdfs(obj):
            if isinstance(obj, dict):
                if "pdf_path" in obj and obj["pdf_path"]:
                    yield obj["pdf_path"]
                for v in obj.values():
                    yield from find_pdfs(v)
            elif isinstance(obj, list):
                for item in obj:
                    yield from find_pdfs(item)

        for pdf_path in find_pdfs(result_data):
            if pdf_path in seen_paths:
                continue
            seen_paths.add(pdf_path)

            # Normalize the absolute path
            abs_path = os.path.abspath(pdf_path)
            if not os.path.exists(abs_path):
                continue

            # Build a relative URL path from the outputs dir parent
            outputs_parent = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
            rel_path = os.path.relpath(abs_path, outputs_parent).replace("\\", "/")
            stat = os.stat(abs_path)
            pdfs.append({
                "name": os.path.basename(abs_path),
                "path": rel_path,
                "url": f"http://localhost:8000/{rel_path}",
                "size": stat.st_size,
                "modified": stat.st_mtime,
                "execution_id": str(execution.id)
            })

    return {"pdfs": pdfs, "latest_timeline": latest_timeline}




@router.post("/generate-from-text")
async def generate_dag_from_text(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    NLP-to-DAG: Takes a natural language description and returns a fully-formed
    workflow definition (nodes + edges) ready to be loaded into the React Flow canvas.
    """
    body = await request.json()
    description = body.get("description", "").strip()
    if not description:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="description is required")

    from app.framework.llm import generate_json

    system_prompt = """You are a Workflow DAG designer for an AI multi-agent platform called Nexus.
Your job is to convert a natural language pipeline description into a structured JSON workflow definition.

Available node types and their purposes:
- research: Web/data research
- analyst: Data analysis, insights
- writer: Writing, copywriting, content generation
- coder: Code generation, scripting
- product_manager: PRDs, user stories, requirements
- software_architect: Technical architecture, system design
- ui_ux_designer: UI designs, wireframes, personas
- frontend_developer: Frontend code (React, HTML, CSS)
- backend_developer: Backend code (FastAPI, Node, Django)
- qa: Quality assurance, testing
- security: Security auditing
- devops: CI/CD, Docker, deployment
- marketing: Marketing strategy, campaigns
- sales: Sales scripts, outreach
- critic: Reviews and critiques output from prior agents
- orchestrator: High-level task delegation

Rules:
1. Choose the most appropriate nodeType from the list above for each agent.
2. Layout nodes in a left-to-right pipeline flow with x increasing by 250 per step, y alternating between 100 and 250.
3. Connect each node to the next in pipeline order.
4. Generate concise, role-specific systemPrompts for each agent (1-2 sentences max).
5. Return ONLY valid JSON with this exact structure:
{
  "workflow_name": "...",
  "nodes": [
    {"id": "n1", "type": "<nodeType>", "position": {"x": 100, "y": 100}, "data": {"label": "Agent Name", "nodeType": "<nodeType>", "systemPrompt": "..."}}
  ],
  "edges": [
    {"id": "e1", "source": "n1", "target": "n2", "animated": true}
  ]
}"""

    user_prompt = f"Create a workflow DAG for: {description}"

    result = await generate_json(system_prompt, user_prompt)
    return result


@router.post("/transcribe-audio")
async def transcribe_audio(
    audio: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    Transcribe uploaded audio using Groq Whisper.
    Accepts any audio format (webm, wav, mp3, ogg).
    Returns { transcript: str }
    """
    import io
    from config import settings
    from groq import Groq

    api_keys = [k.strip() for k in settings.GROQ_API_KEYS.split(",") if k.strip()]
    if not api_keys:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail="No GROQ_API_KEYS configured")

    audio_bytes = await audio.read()
    if len(audio_bytes) == 0:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Empty audio file received")

    last_error = None
    for api_key in api_keys:
        try:
            client = Groq(api_key=api_key)
            # Groq Whisper requires a file-like object with a filename
            audio_file = (audio.filename or "recording.webm", io.BytesIO(audio_bytes), audio.content_type or "audio/webm")
            transcription = client.audio.transcriptions.create(
                model="whisper-large-v3",
                file=audio_file,
                response_format="text"
            )
            text = transcription if isinstance(transcription, str) else transcription.text
            return {"transcript": text.strip()}
        except Exception as e:
            last_error = str(e)
            continue

    from fastapi import HTTPException
    raise HTTPException(status_code=500, detail=f"Transcription failed: {last_error}")
