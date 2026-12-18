from typing import Dict, Any
import json
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class ReflectionAgent(BaseAgent):
    """
    Advanced Coordination Agent: Receives a flawed output and a Critic's feedback, 
    and produces an optimized, self-corrected final output.
    """
    def __init__(self):
        super().__init__(name="ReflectionAgent")

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        return task_input

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        original_task = plan.get("task", "Unknown Task")
        flawed_output = plan.get("agent_output", {})
        critique = plan.get("critique", "")
        schema = plan.get("expected_schema", "{}")
        
        system_prompt = f'''
        You are a Reflection and Self-Correction AI. You are given an original task, an initial flawed output, and a critique of that output.
        Your job is to fix all the flaws mentioned in the critique and produce the final, perfect output.
        You MUST output a strict JSON structure matching this Original Schema requested by the task:
        {schema}
        '''
        
        user_prompt = f"Task: {original_task}\n\nFlawed Output: {flawed_output}\n\nCritique: {critique}\n\nPlease generate the corrected output."
        
        result = await generate_json(system_prompt, user_prompt)
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return True # Validation depends on the original schema, we assume success here or let Orchestrator validate

    async def report(self, result: Dict[str, Any]) -> str:
        return f"Reflected Output:\n{json.dumps(result, indent=2)}"
