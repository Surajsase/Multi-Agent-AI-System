import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class QAAgent(BaseAgent):
    """
    Specialist agent for Quality Assurance, generating test plans, edge-case scenarios,
    and automated testing scripts (Unit/Integration/UI tests).
    """
    def __init__(self, name: str = "QAAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate QA test plan.")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal QA Engineer. Analyze the product requirements and generated code.
        Generate a comprehensive Test Plan and automated test scripts (e.g., PyTest or Jest).
        Output a strict JSON structure matching this Schema:
        {
            "test_plan_summary": "String",
            "test_cases": [
                {"id": "TC001", "description": "String", "expected_result": "String", "type": "Functional|Edge|Negative"}
            ],
            "risk_areas": ["String"],
            "automated_tests": [
                {"filename": "String", "code": "String"}
            ]
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"qa_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        saved_files = []
        
        # Save automated test scripts
        for test in result.get("automated_tests", []):
            test_path = os.path.join(outputs_dir, test.get("filename", "test.py"))
            with open(test_path, "w", encoding="utf-8") as f:
                f.write(test.get("code", ""))
            saved_files.append(test_path)
            
        result["saved_files"] = saved_files
        
        # Save to memory
        await self.memory.save(
            key=f"qa_plan:{result.get('test_plan_summary', 'plan')[:15]}",
            data={"content": json.dumps(result), "metadata": {"type": "qa"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "test_cases" in result and len(result["test_cases"]) > 0

    async def report(self, result: Dict[str, Any]) -> str:
        report = "QA Analysis Complete.\n"
        report += f"Generated {len(result.get('test_cases', []))} test cases.\n"
        report += f"Generated {len(result.get('automated_tests', []))} automated test scripts.\n"
        return report
