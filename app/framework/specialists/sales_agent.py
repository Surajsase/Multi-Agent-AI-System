import json
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class SalesAgent(BaseAgent):
    """
    Specialist agent for Lead Generation, Cold Outreach templates, and Sales Scripts.
    """
    def __init__(self, name: str = "SalesAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate sales strategy.")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a VP of Sales. Analyze the product context.
        Generate a Sales Strategy including a cold email sequence and a discovery call script.
        Output a strict JSON structure matching this Schema:
        {
            "ideal_customer_profile": "String",
            "cold_email_sequence": [
                {"day": "Integer", "subject": "String", "body": "String"}
            ],
            "discovery_call_script": [
                {"stage": "String", "talking_points": ["String"]}
            ],
            "objection_handling": [
                {"objection": "String", "rebuttal": "String"}
            ]
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        await self.memory.save(
            key=f"sales:{result.get('ideal_customer_profile', 'icp')[:15]}",
            data={"content": json.dumps(result), "metadata": {"type": "sales"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "cold_email_sequence" in result

    async def report(self, result: Dict[str, Any]) -> str:
        report = "Sales Strategy Complete.\n"
        report += f"ICP: {result.get('ideal_customer_profile')}\n"
        report += f"Generated {len(result.get('cold_email_sequence', []))} cold emails.\n"
        report += f"Generated {len(result.get('objection_handling', []))} objection rebuttals.\n"
        return report
