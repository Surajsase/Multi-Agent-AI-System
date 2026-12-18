import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class BackendDeveloperAgent(BaseAgent):
    """
    Specialist agent for generating Backend application code
    (FastAPI/Spring Boot, REST APIs, Models) based on architecture.
    """
    def __init__(self, name: str = "BackendDeveloperAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate Backend Code")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal Backend Developer. Analyze the architecture and API contracts.
        Generate the backend codebase structure (defaulting to Python/FastAPI unless specified otherwise).
        
        Output strict JSON matching this schema:
        {
            "dependencies": ["String"],
            "models": [
                {"name": "String", "path": "String", "code": "String"}
            ],
            "controllers": [
                {"name": "String", "path": "String", "code": "String"}
            ],
            "services": [
                {"name": "String", "path": "String", "code": "String"}
            ],
            "main": {"path": "main.py", "code": "String"}
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"backend_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        saved_files = []
        
        for category in ["models", "controllers", "services"]:
            for item in result.get(category, []):
                path = item.get("path", "").lstrip("/")
                if not path:
                    path = f"app/{category}/{item.get('name', 'file')}.py"
                full_path = os.path.join(outputs_dir, path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(item.get("code", ""))
                saved_files.append(full_path)
                
        main_file = result.get("main", {})
        if main_file:
            full_path = os.path.join(outputs_dir, main_file.get("path", "main.py"))
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(main_file.get("code", ""))
            saved_files.append(full_path)
            
        # Write requirements.txt
        dependencies = result.get("dependencies", [])
        if dependencies:
            req_path = os.path.join(outputs_dir, "requirements.txt")
            with open(req_path, "w", encoding="utf-8") as f:
                f.write("\n".join(dependencies))
            saved_files.append(req_path)
            
        result["saved_files"] = saved_files
        
        await self.memory.save(
            key=f"backend_code:{uuid.uuid4().hex[:8]}",
            data={"content": "Backend generation complete.", "metadata": {"type": "backend"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "saved_files" in result and len(result["saved_files"]) > 0

    async def report(self, result: Dict[str, Any]) -> str:
        report = "Backend Development Complete.\n"
        report += f"Generated {len(result.get('controllers', []))} controllers and {len(result.get('models', []))} models.\n"
        report += "Saved Files:\n"
        for f in result.get("saved_files", [])[:5]:
            report += f"- {f}\n"
        if len(result.get("saved_files", [])) > 5:
            report += f"... and {len(result.get('saved_files', [])) - 5} more files.\n"
        return report
