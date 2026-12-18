from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.execution.models import Execution, Task
from app.execution.schemas import ExecutionCreate, TaskCreate
from app.common.exceptions import NotFoundException
import uuid

async def create_execution(db: AsyncSession, execution_in: ExecutionCreate) -> Execution:
    db_execution = Execution(
        workflow_id=execution_in.workflow_id,
        status="PENDING",
        result=execution_in.input_data
    )
    db.add(db_execution)
    await db.commit()
    await db.refresh(db_execution)
    return db_execution

async def get_execution(db: AsyncSession, execution_id: uuid.UUID) -> Execution:
    result = await db.execute(select(Execution).where(Execution.id == execution_id))
    execution = result.scalars().first()
    if not execution:
        raise NotFoundException("Execution not found")
    return execution

async def get_workflow_executions(db: AsyncSession, workflow_id: uuid.UUID) -> list[Execution]:
    result = await db.execute(select(Execution).where(Execution.workflow_id == workflow_id))
    return list(result.scalars().all())
