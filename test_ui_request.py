import asyncio
import aiohttp
import json
import sys

async def main():
    sys.path.append('e:/Mega/multi_agent_platform')
    from app.common.security import create_access_token
    token = create_access_token({"sub": "e26096905b094c099b139c9b00904654"})
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json", "Accept": "text/event-stream"}
    
    url_projects = "http://localhost:3000/api/v1/projects/"
    async with aiohttp.ClientSession() as session:
        # Use port 3000 to test the proxy!
        async with session.get(url_projects, headers=headers) as resp:
            projects = await resp.json()
            if not projects:
                print("No projects")
                return
            pid = projects[0]['id']
        
        async with session.get(f"http://localhost:3000/api/v1/agents/project/{pid}", headers=headers) as resp:
            agents = await resp.json()
            if not agents:
                print("No custom agents")
                return
            agent_id = agents[0]['id']
            print("Found custom agent:", agent_id)
            
        url = "http://localhost:3000/api/v1/agents/debate"
        data = {"topic": "test", "agent_ids": [agent_id, "sys-security"], "max_turns": 2}
        
        async with session.post(url, headers=headers, json=data) as resp:
            print("Debate Status:", resp.status)
            print("Debate Body:", await resp.text())

asyncio.run(main())
