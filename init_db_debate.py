import asyncio
from database import engine, Base
import app.agent.models
import app.auth.models

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

asyncio.run(init_db())
