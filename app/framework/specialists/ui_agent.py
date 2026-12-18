import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class UIAgent(BaseAgent):
    """
    Specialist agent for generating Frontend UI screens (HTML/CSS/Tailwind) based on Product Requirements.
    """
    def __init__(self, name: str = "UIAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate UI screens.")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal Frontend Designer. Analyze the product requirements.
        Generate the raw HTML and Tailwind CSS code for the primary UI screens required by the product.
        Schema:
        {
            "design_system": {"colors": ["String"], "typography": "String"},
            "screens": [
                {"name": "String (e.g. Dashboard)", "html_content": "String (raw HTML with Tailwind classes)"}
            ]
        }
        Ensure the HTML is complete with <html>, <head> (including Tailwind CDN), and <body> tags.
        Do not wrap the html_content in markdown blocks inside the JSON.
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        # Save screens to disk
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"ui_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        saved_screens = []
        for screen in result.get("screens", []):
            name = screen.get("name", "screen").lower().replace(" ", "_")
            html = screen.get("html_content", "")
            if html:
                file_path = os.path.join(outputs_dir, f"{name}.html")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(html)
                saved_screens.append(file_path)
                
        result["saved_files"] = saved_screens
        
        await self.memory.save(
            key=f"ui_design:{uuid.uuid4().hex[:8]}",
            data={"content": json.dumps(result), "metadata": {"type": "ui"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "saved_files" in result and len(result["saved_files"]) > 0

    async def report(self, result: Dict[str, Any]) -> str:
        report = "UI Design Complete.\n"
        report += f"Generated {len(result.get('screens', []))} screens.\n"
        report += "Saved Files:\n"
        for f in result.get("saved_files", []):
            report += f"- {f}\n"
        return report
