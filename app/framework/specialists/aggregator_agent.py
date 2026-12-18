import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_text
from app.framework.tools.pdf_exporter import export_markdown_to_pdf

class AggregatorAgent(BaseAgent):
    """
    Specialist agent for collecting, validating, merging, and compiling final deliverables from upstream agents.
    """
    def __init__(self, name: str = "AggregatorAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        """Extract upstream results and determine compilation strategy."""
        upstream_results = task_input.get("upstream_results", {})
        task = task_input.get("task", "Merge and compile final report.")
        
        return {
            "task": task,
            "upstream_results": upstream_results
        }

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Merge outputs, resolve conflicts, and generate final deliverables."""
        task = plan["task"]
        upstream_results = plan["upstream_results"]
        
        if not upstream_results:
            return {"error": "AggregatorAgent requires upstream_results to merge."}
            
        # Serialize the upstream outputs to feed to the LLM
        # We cap the depth to avoid massive token usage on nested data, but for now we'll dump it directly.
        upstream_str = json.dumps(upstream_results, default=str, indent=2)
        
        system_prompt = '''
        You are an Executive Editor compiling a Master Deliverable.
        You have received data from multiple specialist agents (e.g., Research, Analysis, Writing).
        Your job is to:
        1. Validate accuracy and consistency across the reports.
        2. Resolve any factual conflicts by prioritizing quantitative data (from Analysts) and hard facts (from Researchers) over general prose.
        3. Merge the information logically into a single, cohesive, highly professional Markdown document.
        
        Output ONLY the raw markdown content. No conversational text.
        Use appropriate headers (#, ##, ###), lists, and formatting.
        '''
        
        user_prompt = f"Task: {task}\n\nUpstream Agent Results:\n{upstream_str}\n\nGenerate the final Master Document in Markdown format:"
        
        # 1. Generate final Markdown
        final_markdown = await generate_text(system_prompt, user_prompt)
        
        # 2. Export to PDF
        pdf_path = export_markdown_to_pdf(final_markdown, output_filename=f"master_document_{uuid.uuid4().hex[:6]}.pdf")
        
        # 3. Save to Memory
        doc_key = f"aggregator_output:{uuid.uuid4().hex[:8]}"
        final_result = {
            "status": "success",
            "markdown": final_markdown,
            "pdf_path": pdf_path,
            "merged_tasks": list(upstream_results.keys())
        }
        
        await self.memory.save(
            key=doc_key,
            data={"content": final_markdown, "metadata": {"type": "master_document"}},
            memory_type="long"
        )
        
        return final_result

    async def validate(self, result: Dict[str, Any]) -> bool:
        """Validate that the markdown isn't empty and the PDF was generated."""
        if result.get("error"):
            return False
        if not result.get("markdown") or len(result["markdown"]) < 100:
            return False
        if not os.path.exists(result.get("pdf_path", "")):
            return False
        return True

    async def report(self, result: Dict[str, Any]) -> str:
        """Format the output for the user."""
        if result.get("error"):
            return f"Aggregator Failed: {result['error']}"
            
        report = "Aggregator Compilation Complete.\n"
        report += f"Merged Subtasks: {', '.join(result.get('merged_tasks', []))}\n"
        report += f"Final PDF Exported to: {result['pdf_path']}\n"
        report += "\nMarkdown Preview (first 500 chars):\n"
        report += f"{result['markdown'][:500]}...\n"
        
        return report
