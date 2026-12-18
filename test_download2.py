import asyncio
import aiohttp
import sqlite3

async def main():
    conn = sqlite3.connect('e:/Mega/multi_agent_platform/nexus.db')
    cur = conn.cursor()
    cur.execute("SELECT id FROM users LIMIT 1")
    user_id = cur.fetchone()[0]
    
    cur.execute("SELECT id FROM projects WHERE owner_id = ? LIMIT 1", (user_id,))
    project_row = cur.fetchone()
    if not project_row:
        print("No project found")
        return
        
    project_id = project_row[0]
    
    import sys
    sys.path.append('e:/Mega/multi_agent_platform')
    from app.auth.security import create_access_token
    token = create_access_token({"sub": user_id})
    
    headers = {"Authorization": f"Bearer {token}"}
    
    url = f"http://localhost:8000/api/v1/workspace/{project_id}/download"
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            print("Workspace Download Status:", resp.status)
            if resp.status != 200:
                print("Workspace Error:", await resp.text())
            else:
                data = await resp.read()
                print("Workspace Zip size:", len(data))

    # Test swarm API
    cur.execute("SELECT swarm_id FROM swarms ORDER BY created_at DESC LIMIT 1")
    swarm_row = cur.fetchone()
    if swarm_row:
        swarm_id = swarm_row[0]
        url = f"http://localhost:8000/api/v1/swarm/{swarm_id}/download"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as resp:
                print("Swarm Download Status:", resp.status)
                if resp.status != 200:
                    print("Swarm Error:", await resp.text())
                else:
                    data = await resp.read()
                    print("Swarm Zip size:", len(data))

asyncio.run(main())
