import asyncio
import sqlite3
from uuid import UUID

async def main():
    import sys
    sys.path.append('e:/Mega/multi_agent_platform')
    from app.database import AsyncSessionLocal
    from app.agent.swarm_router import get_workspace_dir
    
    project_id_str = "5e982450-07a1-4d8a-acf2-3faef24997b8"
    pid = UUID(project_id_str)
    
    async with AsyncSessionLocal() as db:
        workspace_dir = await get_workspace_dir(pid, db)
        print("WORKSPACE DIR:", workspace_dir)
        import os
        print("EXISTS:", os.path.exists(workspace_dir))
        if os.path.exists(workspace_dir):
            print("FILES:", os.listdir(workspace_dir))

asyncio.run(main())
