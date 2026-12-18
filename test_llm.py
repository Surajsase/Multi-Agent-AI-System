import asyncio
import os
import json
from app.framework.llm import generate_json

async def test():
    system_prompt = """You are an expert Analyst. Review the provided data, statistical summaries, or upstream requirements.
Detect trends, analyze requirements, identify anomalies, and provide actionable insights.
You MUST output strict JSON matching exactly this schema:
{
    "insights": ["insight 1", "insight 2"],
    "kpis": {"metric1": "value", "metric2": "value"}
}"""
    user_prompt = "User Request: Analyze the full video transcript.\\n\\nUpstream Data:\\n" + json.dumps({
        "prompt": "https://youtu.be/mdAlEoJ7bHs.",
        "shorts-1": {
            "raw": {
                "title": "Some video title",
                "transcript": "Some transcript text here"
            }
        }
    })
    res = await generate_json(system_prompt, user_prompt)
    print("Result:", res)

asyncio.run(test())
