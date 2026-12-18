import json
import uuid
import os
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json, generate_text
from app.framework.tools.pdf_exporter import export_markdown_to_pdf

class ProductManagerAgent(BaseAgent):
    """
    Specialist agent for translating ideas into Product Requirements Documents (PRDs) and User Stories.
    """
    def __init__(self, name: str = "ProductManagerAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        """Determine what product artifacts need to be created."""
        task = task_input.get("task", "Define product requirements.")
        upstream_results = task_input.get("upstream_results", {})
        
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Generate PRD, User Stories, and compile into PDF."""
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        # 1. Generate JSON structure for tracking metrics/stories
        system_json_prompt = '''
        You are a highly experienced SaaS Product Manager.
        Analyze the request and output a strict JSON structure containing the core user stories and key success metrics.
        Schema:
        {
            "product_name": "String",
            "user_stories": [{"role": "String", "action": "String", "benefit": "String"}],
            "success_metrics": ["String"]
        }
        '''
        user_prompt = f"Task: {task}\nUpstream Context: {upstream}"
        structured_data = await generate_json(system_json_prompt, user_prompt)
        
        # 2. Generate detailed Markdown PRD
        system_md_prompt = '''
        You are a highly experienced SaaS Product Manager.
        Write a comprehensive Product Requirements Document (PRD) in Markdown format.
        Include sections: Executive Summary, Target Audience, Core Features, User Stories, Out of Scope, and Success Metrics.
        Do not use conversational filler, just raw Markdown.
        '''
        markdown_content = await generate_text(system_md_prompt, user_prompt)
        
        # 3. Export to PDF
        pdf_path = export_markdown_to_pdf(markdown_content, output_filename=f"PRD_{uuid.uuid4().hex[:8]}.pdf")
        
        # 4. Save to Memory
        doc_key = f"prd:{structured_data.get('product_name', 'project')}:{uuid.uuid4().hex[:6]}"
        final_result = {
            "product_name": structured_data.get("product_name"),
            "user_stories": structured_data.get("user_stories", []),
            "success_metrics": structured_data.get("success_metrics", []),
            "pdf_path": pdf_path,
            "markdown": markdown_content
        }
        
        await self.memory.save(
            key=doc_key,
            data={"content": json.dumps(final_result), "metadata": {"type": "prd"}},
            memory_type="long"
        )
        
        return final_result

    async def validate(self, result: Dict[str, Any]) -> bool:
        """Validate PRD contains stories and PDF exists."""
        if not result.get("user_stories") or not os.path.exists(result.get("pdf_path", "")):
            return False
        return True

    async def report(self, result: Dict[str, Any]) -> str:
        report = f"Product Manager Analysis Complete for '{result.get('product_name')}'.\n"
        report += f"Generated {len(result.get('user_stories', []))} User Stories.\n"
        report += f"PRD exported to PDF: {result.get('pdf_path')}\n"
        return report
