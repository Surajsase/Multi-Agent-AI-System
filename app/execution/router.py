import uuid
from typing import List
from fastapi import APIRouter, Depends, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from app.execution import schemas, service, worker
from app.auth.models import User
from app.common.dependencies import get_current_user

router = APIRouter(prefix="/executions", tags=["Executions"])

@router.post("", response_model=schemas.ExecutionResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=schemas.ExecutionResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def start_execution(
    execution_in: schemas.ExecutionCreate, 
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    execution = await service.create_execution(db, execution_in)
    
    # Trigger background execution
    background_tasks.add_task(worker.run_workflow_execution, execution.id)
    
    return execution

@router.get("/{execution_id}", response_model=schemas.ExecutionResponse)
async def get_execution(execution_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.get_execution(db, execution_id)

@router.get("/{execution_id}/workflow")
async def get_execution_workflow(execution_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    execution = await service.get_execution(db, execution_id)
    from app.workflow.models import Workflow
    from sqlalchemy.future import select
    result = await db.execute(select(Workflow).where(Workflow.id == execution.workflow_id))
    workflow = result.scalars().first()
    if not workflow:
        return {"nodes": [], "edges": []}
    return workflow.definition

@router.get("/workflow/{workflow_id}", response_model=List[schemas.ExecutionResponse])
async def list_workflow_executions(workflow_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.get_workflow_executions(db, workflow_id)

@router.get("/{execution_id}/result")
async def get_execution_result(execution_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Return the full task output_data for a completed execution."""
    from app.execution.models import Task
    from sqlalchemy.future import select
    tasks_result = await db.execute(select(Task).where(Task.execution_id == execution_id))
    task = tasks_result.scalars().first()
    if not task:
        return {"status": "no_task", "output_data": None}
    return {"status": task.status, "output_data": task.output_data}

@router.get("/{execution_id}/logs")
async def get_execution_logs(execution_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Return all agent execution logs for a given execution, ordered by time."""
    from app.execution.models import Task, AgentExecutionLog
    from sqlalchemy.future import select
    # Get all tasks for this execution
    tasks_result = await db.execute(select(Task).where(Task.execution_id == execution_id))
    tasks = tasks_result.scalars().all()
    task_ids = [t.id for t in tasks]
    if not task_ids:
        return []
    # Get all logs for those tasks
    logs_result = await db.execute(
        select(AgentExecutionLog)
        .where(AgentExecutionLog.task_id.in_(task_ids))
        .order_by(AgentExecutionLog.created_at.asc())
    )
    logs = logs_result.scalars().all()
    return [
        {
            "id": str(log.id),
            "agent_name": log.agent_name,
            "phase": log.phase,
            "message": log.log_message,
            "created_at": log.created_at.isoformat() if log.created_at else None
        }
        for log in logs
    ]

@router.post("/{execution_id}/nodes/{node_id}/feedback")
async def submit_execution_feedback(
    execution_id: uuid.UUID,
    node_id: str,
    feedback: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Submit human-in-the-loop feedback for a paused node.
    Payload: {"action": "approve"|"feedback"|"cancel", "message": "..."}
    """
    import json
    import redis_client
    
    action = feedback.get("action")
    message = feedback.get("message", "")
    
    if action not in ["approve", "feedback", "cancel"]:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Invalid action.")
        
    redis = redis_client.get_redis_client()
    key = f"wf_feedback_{execution_id}_{node_id}"
    
    # Store feedback for the worker to pick up
    await redis.set(key, json.dumps({"action": action, "message": message}), ex=3600)
    
    return {"status": "success", "message": "Feedback submitted."}
