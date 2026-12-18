import asyncio
import aiohttp
import json
import sys

async def main():
    sys.path.append('e:/Mega/multi_agent_platform')
    from app.common.security import create_access_token
    token = create_access_token({"sub": "e26096905b094c099b139c9b00904654"})
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    url = "http://localhost:3000/api/v1/agents/debate"
    data = {"topic": "Design a new login system...", "agent_ids": ["sys-software-architect", "sys-security"], "max_turns": 4}
    
    async with aiohttp.ClientSession() as session:
        async with session.post(url, headers=headers, json=data) as resp:
            print("Status:", resp.status)
            print("Body:", await resp.text())

asyncio.run(main())
