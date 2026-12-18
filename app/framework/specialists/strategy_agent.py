from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_text

class StrategyAgent(BaseAgent):
    """
    Advanced Coordination Agent: Acts before the Orchestrator.
    Retrieves historical lessons from ChromaDB and optimizes the user's initial prompt.
    """
    def __init__(self):
        super().__init__(name="StrategyAgent")

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        return task_input

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        original_task = plan.get("task", "Unknown Task")
        
        # Retrieve relevant lessons from memory
        memory_results = await self.memory.retrieve(
            query_or_key=original_task,
            memory_type="long",
            n_results=3
        )
        
        lessons = []
        if memory_results and memory_results.get("documents"):
            # Flatten the nested lists returned by ChromaDB
            for doc_list in memory_results["documents"]:
                lessons.extend(doc_list)
                
        if not lessons:
            # If no lessons exist yet, just pass through the original task
            return {"optimized_task": original_task, "applied_lessons": []}
            
        lessons_text = "\n- ".join(lessons)
        
        system_prompt = '''
        You are a Principal AI Strategist. Your job is to rewrite the user's initial task prompt to incorporate historical "Lessons Learned".
        Ensure the rewritten prompt implicitly avoids past mistakes by adding explicit constraints or instructions derived from the lessons.
        Output ONLY the rewritten, optimized task prompt. Do not output JSON. Do not include markdown blocks.
        '''
        
        user_prompt = f"Original Task: {original_task}\n\nHistorical Lessons:\n- {lessons_text}\n\nPlease generate the optimized task prompt."
        
        optimized_task = await generate_text(system_prompt, user_prompt)
        
        return {
            "optimized_task": optimized_task.strip(),
            "applied_lessons": lessons
        }

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "optimized_task" in result

    async def report(self, result: Dict[str, Any]) -> str:
        return f"Optimized Strategy:\n{result.get('optimized_task', '')}"
