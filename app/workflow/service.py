from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.workflow.models import Workflow
from app.workflow.schemas import WorkflowCreate, WorkflowUpdate
from app.workflow import schemas
from app.common.exceptions import NotFoundException
import uuid

async def create_workflow(db: AsyncSession, workflow_in: WorkflowCreate) -> Workflow:
    db_workflow = Workflow(
        name=workflow_in.name,
        description=workflow_in.description,
        definition=workflow_in.definition,
        project_id=workflow_in.project_id,
        webhook_enabled=workflow_in.webhook_enabled,
        cron_schedule=workflow_in.cron_schedule,
        is_scheduled=workflow_in.is_scheduled
    )
    db.add(db_workflow)
    await db.commit()
    await db.refresh(db_workflow)
    
    if db_workflow.is_scheduled and db_workflow.cron_schedule:
        from app.workflow.scheduler import schedule_workflow_job
        schedule_workflow_job(db_workflow.id, db_workflow.cron_schedule)
        
    return db_workflow

async def get_project_workflows(db: AsyncSession, project_id: uuid.UUID) -> list[Workflow]:
    result = await db.execute(select(Workflow).where(Workflow.project_id == project_id))
    return list(result.scalars().all())

async def get_workflow(db: AsyncSession, workflow_id: uuid.UUID) -> Workflow:
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    workflow = result.scalars().first()
    if not workflow:
        raise NotFoundException(detail="Workflow not found")
    return workflow

async def update_workflow(db: AsyncSession, workflow_id: uuid.UUID, workflow_in: WorkflowUpdate) -> Workflow:
    workflow = await get_workflow(db, workflow_id)
    update_data = workflow_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workflow, field, value)
    await db.commit()
    await db.refresh(workflow)
    
    from app.workflow.scheduler import schedule_workflow_job, remove_workflow_job
    if workflow.is_scheduled and workflow.cron_schedule:
        schedule_workflow_job(workflow.id, workflow.cron_schedule)
    else:
        remove_workflow_job(workflow.id)
        
    return workflow

async def delete_workflow(db: AsyncSession, workflow_id: uuid.UUID) -> None:
    workflow = await get_workflow(db, workflow_id)
    await db.delete(workflow)
    await db.commit()
    
    from app.workflow.scheduler import remove_workflow_job
    remove_workflow_job(workflow_id)

async def record_workflow_execution(
    db: AsyncSession, 
    session_id: str, 
    original_task: str, 
    final_status: str, 
    dag_state: dict
) -> None:
    """Records the final state of a completed DAG workflow."""
    from app.workflow.models import WorkflowExecution
    
    execution = WorkflowExecution(
        session_id=session_id,
        original_task=original_task,
        final_status=final_status,
        dag_state=dag_state
    )
    db.add(execution)
    await db.commit()

async def get_workflow_execution(db: AsyncSession, session_id: str) -> dict:
    """Retrieves the final DAG state from DB."""
    from app.workflow.models import WorkflowExecution
    result = await db.execute(select(WorkflowExecution).where(WorkflowExecution.session_id == session_id))
    execution = result.scalars().first()
    if not execution:
        raise NotFoundException(detail="Workflow execution not found")
    return {
        "session_id": execution.session_id,
        "original_task": execution.original_task,
        "final_status": execution.final_status,
        "dag_state": execution.dag_state,
        "completed_at": execution.completed_at
    }

async def create_custom_template(db: AsyncSession, template_in: schemas.CustomTemplateCreate, user_id: uuid.UUID):
    from app.workflow.models import CustomTemplate
    db_template = CustomTemplate(
        name=template_in.name,
        description=template_in.description,
        definition=template_in.definition,
        user_id=user_id
    )
    db.add(db_template)
    await db.commit()
    await db.refresh(db_template)
    return db_template

async def update_custom_template(db: AsyncSession, template_id: uuid.UUID, template_in: schemas.CustomTemplateUpdate, user_id: uuid.UUID):
    from app.workflow.models import CustomTemplate
    result = await db.execute(select(CustomTemplate).where(CustomTemplate.id == template_id, CustomTemplate.user_id == user_id))
    db_template = result.scalars().first()
    if not db_template:
        raise NotFoundException("Custom template not found or unauthorized")
        
    if template_in.name is not None:
        db_template.name = template_in.name
    if template_in.description is not None:
        db_template.description = template_in.description
    if getattr(template_in, "definition", None) is not None:
        db_template.definition = template_in.definition
        
    await db.commit()
    await db.refresh(db_template)
    return db_template

async def delete_custom_template(db: AsyncSession, template_id: uuid.UUID, user_id: uuid.UUID):
    from app.workflow.models import CustomTemplate
    result = await db.execute(select(CustomTemplate).where(CustomTemplate.id == template_id, CustomTemplate.user_id == user_id))
    db_template = result.scalars().first()
    if not db_template:
        raise NotFoundException("Custom template not found or unauthorized")
        
    await db.delete(db_template)
    await db.commit()
    return {"message": "Template deleted successfully"}

async def get_user_custom_templates(db: AsyncSession, user_id: uuid.UUID):
    from app.workflow.models import CustomTemplate
    result = await db.execute(select(CustomTemplate).where(CustomTemplate.user_id == user_id).order_by(CustomTemplate.created_at.desc()))
    return list(result.scalars().all())
