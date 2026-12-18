import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class UIUXDesignerAgent(BaseAgent):
    """
    Specialist agent for generating comprehensive UI/UX designs,
    including User Personas, User Journeys, Information Architecture,
    Wireframes, Responsive Layouts, and Figma-ready JSON.
    """
    def __init__(self, name: str = "UIUXDesignerAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate comprehensive UI/UX designs.")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal UI/UX Designer. Analyze the product requirements.
        You must generate a comprehensive design package including:
        1. User Personas
        2. User Journeys
        3. Information Architecture (Site Map)
        4. Design System Tokens (Figma-ready JSON)
        5. Component Specifications
        
        Output strict JSON matching this schema:
        {
            "personas": [
                {"name": "String", "role": "String", "goals": ["String"], "pain_points": ["String"]}
            ],
            "journeys": [
                {"scenario": "String", "steps": ["String"]}
            ],
            "information_architecture": {
                "pages": [
                    {"name": "String", "sub_pages": ["String"]}
                ]
            },
            "figma_tokens": {
                "colors": {"primary": "String", "secondary": "String", "background": "String", "text": "String"},
                "typography": {"fontFamily": "String", "baseSize": "String"},
                "spacing": {"small": "String", "medium": "String", "large": "String"}
            },
            "component_specs": [
                {"component": "String", "description": "String", "states": ["String"]}
            ]
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        # Save JSON output to disk
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"ui_ux_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        file_path = os.path.join(outputs_dir, "figma_design_tokens.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
            
        result["saved_files"] = [file_path]
        
        await self.memory.save(
            key=f"ui_ux_design:{uuid.uuid4().hex[:8]}",
            data={"content": json.dumps(result), "metadata": {"type": "ui_ux"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "saved_files" in result and len(result["saved_files"]) > 0

    async def report(self, result: Dict[str, Any]) -> str:
        report = "UI/UX Design Package Complete.\n"
        report += f"Generated {len(result.get('personas', []))} Personas and {len(result.get('journeys', []))} Journeys.\n"
        report += "Saved Figma Tokens to:\n"
        for f in result.get("saved_files", []):
            report += f"- {f}\n"
        return report
