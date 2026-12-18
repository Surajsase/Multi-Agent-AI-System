from typing import Dict, Any
import json
import uuid
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class LearningAgent(BaseAgent):
    """
    Advanced Coordination Agent: Analyzes a completed workflow execution.
    Extracts meta-lessons and stores them in ChromaDB to improve future workflows.
    """
    def __init__(self):
        super().__init__(name="LearningAgent")

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        return task_input

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        workflow_state = plan.get("workflow_state", {})
        
        system_prompt = '''
        You are a Principal AI Learning Analyst. Analyze the final state of an AI multi-agent workflow.
        Look for recurring errors, inefficient plans, failed tasks, or highly successful strategies.
        Extract 1-3 highly actionable "Meta-Lessons" that should be applied to future workflows to prevent mistakes or improve efficiency.
        Output a strict JSON structure matching this Schema:
        {
            "analysis_summary": "String",
            "lessons_learned": [
                {"lesson": "String", "context": "When generating X, always ensure Y..."}
            ]
        }
        '''
        
        user_prompt = f"Workflow State:\n{workflow_state}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        # Store lessons in memory
        for lesson_data in result.get("lessons_learned", []):
            lesson_text = f"Context: {lesson_data['context']} | Lesson: {lesson_data['lesson']}"
            
            await self.memory.save(
                key=f"lesson_{uuid.uuid4().hex[:8]}",
                data={"content": lesson_text, "metadata": {"source": "learning_agent", "type": "meta_lesson"}},
                memory_type="long"
            )
            
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "lessons_learned" in result

    async def report(self, result: Dict[str, Any]) -> str:
        return f"Lessons Learned:\n{json.dumps(result, indent=2)}"
