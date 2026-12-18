import asyncio
from database import engine, Base
from app.auth.models import User
from app.agent.models import Agent
from app.workflow.models import Workflow, WorkflowExecution
from app.execution.models import Execution, Task, AgentExecutionLog
from app.workspace.models import Document, Requirement

async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

if __name__ == "__main__":
    asyncio.run(init_models())
