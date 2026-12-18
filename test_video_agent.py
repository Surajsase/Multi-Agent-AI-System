import asyncio
from app.framework.specialists.video_fetch_agent import VideoFetchAgent

async def test():
    agent = VideoFetchAgent()
    input_data = {
        "query": "Retrieve the transcript of the provided YouTube URL.",
        "task": "Retrieve the transcript of the provided YouTube URL.",
        "upstream_results": {"prompt": "Please analyze this video https://youtu.be/mdAlEoJ7bHs."}
    }
    plan = await agent.plan(input_data)
    print("Plan:", plan)
    
    res = await agent.execute(plan)
    if "transcript" in res:
        print("Transcript length:", len(res["transcript"]))
    else:
        print("Error:", res)
        
    report = await agent.report(res)
    print("Report:", report[:200])

if __name__ == "__main__":
    asyncio.run(test())
