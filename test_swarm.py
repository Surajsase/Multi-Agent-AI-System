import asyncio
import aiohttp
import sqlite3

async def main():
    conn = sqlite3.connect('e:/Mega/multi_agent_platform/test.db')
    cur = conn.cursor()
    cur.execute("SELECT id FROM users LIMIT 1")
    user_row = cur.fetchone()
    if not user_row:
        print("No user found")
        return
    user_id = user_row[0]
    
    import sys
    sys.path.append('e:/Mega/multi_agent_platform')
    from app.auth.security import create_access_token
    token = create_access_token({"sub": user_id})
    headers = {"Authorization": f"Bearer {token}"}
    
    # We want to test downloading the latest swarm
    import os
    import json
    history_dir = "e:/Mega/multi_agent_platform/outputs/swarms"
    files = os.listdir(history_dir)
    if not files:
        print("No swarms found")
        return
        
    latest_file = max([os.path.join(history_dir, f) for f in files], key=os.path.getmtime)
    swarm_id = os.path.basename(latest_file).replace(".json", "")
    
    url = f"http://localhost:8000/api/v1/swarm/{swarm_id}/download"
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            print("Status:", resp.status)
            if resp.status != 200:
                print("Error:", await resp.text())
            else:
                data = await resp.read()
                print("Zip size:", len(data))

asyncio.run(main())
