from typing import Dict, Any
import json
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class CriticAgent(BaseAgent):
    """
    Advanced Coordination Agent: Reviews an agent's output against the original prompt.
    Identifies flaws, hallucinations, missed requirements, and logic gaps.
    """
    def __init__(self):
        super().__init__(name="CriticAgent")

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        return task_input # Planning is passed through

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        original_task = plan.get("task", "Unknown Task")
        agent_output = plan.get("agent_output", {})
        
        system_prompt = '''
        You are a Principal AI Critic. Your job is to aggressively and logically review another AI agent's output against the user's original task.
        Identify any flaws, missing requirements, hallucinations, or areas where edge cases were ignored.
        If the output is perfect, set `is_flawed` to false and `critique` to an empty string.
        Output a strict JSON structure matching this Schema:
        {
            "is_flawed": Boolean,
            "critique": "Detailed explanation of flaws and what needs to be fixed. Empty if perfect.",
            "severity": "High|Medium|Low|None"
        }
        '''
        
        user_prompt = f"Original Task: {original_task}\n\nAgent Output: {agent_output}"
        
        result = await generate_json(system_prompt, user_prompt)
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "is_flawed" in result

    async def report(self, result: Dict[str, Any]) -> str:
        return f"Critique Output:\n{json.dumps(result, indent=2)}"
