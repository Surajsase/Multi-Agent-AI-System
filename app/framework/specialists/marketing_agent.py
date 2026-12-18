import json
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class MarketingAgent(BaseAgent):
    """
    Specialist agent for Go-To-Market strategies, Landing Page copy, and SEO campaigns.
    """
    def __init__(self, name: str = "MarketingAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate marketing strategy.")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Chief Marketing Officer. Analyze the product context.
        Generate a Go-To-Market strategy, landing page copy, and a 3-post social media campaign.
        Output a strict JSON structure matching this Schema:
        {
            "target_personas": ["String"],
            "value_proposition": "String",
            "landing_page_copy": {"headline": "String", "subheadline": "String", "call_to_action": "String"},
            "social_media_posts": [
                {"platform": "Twitter|LinkedIn", "content": "String"}
            ]
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        await self.memory.save(
            key=f"marketing:{result.get('value_proposition', 'campaign')[:15]}",
            data={"content": json.dumps(result), "metadata": {"type": "marketing"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "landing_page_copy" in result

    async def report(self, result: Dict[str, Any]) -> str:
        report = "Marketing Strategy Complete.\n"
        report += f"Value Prop: {result.get('value_proposition')}\n"
        report += f"Generated {len(result.get('social_media_posts', []))} social media posts.\n"
        report += f"Target Personas: {', '.join(result.get('target_personas', []))}\n"
        return report
