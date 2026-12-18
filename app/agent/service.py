from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.agent.models import Agent
from app.agent.schemas import AgentCreate, AgentUpdate
from app.common.exceptions import NotFoundException
from app.framework.llm import generate_text
import uuid

async def create_agent(db: AsyncSession, agent_in: AgentCreate) -> Agent:
    db_agent = Agent(
        name=agent_in.name,
        description=agent_in.description,
        model_name=agent_in.model_name,
        system_prompt=agent_in.system_prompt,
        capabilities=agent_in.capabilities,
        memory_enabled=agent_in.memory_enabled,
        status=agent_in.status,
        project_id=agent_in.project_id
    )
    db.add(db_agent)
    await db.commit()
    await db.refresh(db_agent)
    return db_agent

async def get_project_agents(db: AsyncSession, project_id: uuid.UUID) -> list[Agent]:
    result = await db.execute(select(Agent).where(Agent.project_id == project_id))
    return list(result.scalars().all())

async def get_agent(db: AsyncSession, agent_id: uuid.UUID) -> Agent:
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalars().first()
    if not agent:
        raise NotFoundException(detail="Agent not found")
    return agent

async def update_agent(db: AsyncSession, agent_id: uuid.UUID, agent_in: AgentUpdate) -> Agent:
    agent = await get_agent(db, agent_id)
    update_data = agent_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(agent, key, value)
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    return agent

async def delete_agent(db: AsyncSession, agent_id: uuid.UUID) -> None:
    agent = await get_agent(db, agent_id)
    await db.delete(agent)
    await db.commit()

async def chat_with_agent(db: AsyncSession, agent_id: uuid.UUID, message: str) -> str:
    agent = await get_agent(db, agent_id)
    # Use the agent's system prompt and the user's message
    response = await generate_text(system_prompt=agent.system_prompt, user_prompt=message)
    return response
