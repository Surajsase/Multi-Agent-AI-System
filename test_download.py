import asyncio
import aiohttp
import json

async def main():
    # We need a project ID and a token
    # Let's hit the DB to get a user token and project
    import sqlite3
    conn = sqlite3.connect('e:/Mega/multi_agent_platform/db.sqlite3')
    cur = conn.cursor()
    cur.execute("SELECT id FROM users LIMIT 1")
    user_id = cur.fetchone()[0]
    
    cur.execute("SELECT id FROM projects WHERE owner_id = ? LIMIT 1", (user_id,))
    project_row = cur.fetchone()
    if not project_row:
        print("No project found")
        return
        
    project_id = project_row[0]
    
    # Let's get the token
    # Just hit the login endpoint
    async with aiohttp.ClientSession() as session:
        # Instead of login, we can just hit the download endpoint directly since we are on the same machine?
        # Actually we need the token. Let's just create an access token using app.auth.security
        import sys
        sys.path.append('e:/Mega/multi_agent_platform')
        from app.auth.security import create_access_token
        token = create_access_token({"sub": user_id})
        
        headers = {"Authorization": f"Bearer {token}"}
        # First ensure a deployment exists
        cur.execute("SELECT repository_url FROM deployments WHERE project_id = ? ORDER BY created_at DESC LIMIT 1", (project_id,))
        dep_row = cur.fetchone()
        print("Deployment:", dep_row)
        
        url = f"http://localhost:8000/api/v1/workspace/{project_id}/download"
        async with session.get(url, headers=headers) as resp:
            print("Status:", resp.status)
            if resp.status != 200:
                print("Error:", await resp.text())
            else:
                data = await resp.read()
                print("Zip size:", len(data))

asyncio.run(main())
