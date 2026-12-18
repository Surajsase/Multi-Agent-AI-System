import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class SoftwareArchitectAgent(BaseAgent):
    """
    Specialist agent for generating Software Architecture.
    Outputs HLD, LLD, ER Diagrams, API Contracts, and Service/Deployment Architectures.
    """
    def __init__(self, name: str = "SoftwareArchitectAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate System Architecture")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal Software Architect. Analyze the product requirements and UI/UX designs.
        Generate a comprehensive software architecture document.
        Support both Monolithic and Microservices architectures based on the scale of the requirements.
        
        Output strict JSON matching this schema:
        {
            "architecture_type": "String (Monolithic or Microservices)",
            "hld": {"description": "String", "components": ["String"]},
            "lld": {"description": "String", "modules": ["String"]},
            "er_diagram": "String (Mermaid syntax for ER Diagram)",
            "api_contracts": [
                {"endpoint": "String", "method": "String", "request_body": "String", "response_body": "String"}
            ],
            "service_architecture": "String (Description of services and their interactions)",
            "deployment_architecture": "String (Description of deployment strategy, e.g., Docker, Kubernetes, AWS)"
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        # Save JSON output to disk
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"arch_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        file_path = os.path.join(outputs_dir, "architecture_design.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
            
        result["saved_files"] = [file_path]
        
        await self.memory.save(
            key=f"architecture:{uuid.uuid4().hex[:8]}",
            data={"content": json.dumps(result), "metadata": {"type": "architecture"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "saved_files" in result and len(result["saved_files"]) > 0

    async def report(self, result: Dict[str, Any]) -> str:
        report = f"Software Architecture Complete ({result.get('architecture_type', 'Unknown')}).\n"
        report += f"Generated {len(result.get('api_contracts', []))} API Contracts.\n"
        report += "Saved Architecture Document to:\n"
        for f in result.get("saved_files", []):
            report += f"- {f}\n"
        return report
