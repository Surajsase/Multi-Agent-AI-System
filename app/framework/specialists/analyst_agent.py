import json
import os
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json
from app.framework.tools.data_analyzer import load_and_clean_data, generate_summary_stats, generate_charts

class AnalystAgent(BaseAgent):
    """
    Specialist agent for analyzing datasets, generating charts, and extracting statistical insights.
    """
    def __init__(self, name: str = "AnalystAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        """Determine what analysis needs to be done based on the request."""
        file_path = task_input.get("file_path")
        query = task_input.get("query", task_input.get("task", "General Analysis"))
        upstream_results = task_input.get("upstream_results", {})
        
        # If file_path is not explicitly passed, try to extract it from the query/task text
        if not file_path:
            import re
            # Match file_path="path/to/file" or file="path/to/file" or path="path/to/file"
            match = re.search(r'(?:file_path|file|path)\s*[:=]\s*[\'"]?([^\'"\s]+)[\'"]?', query, re.IGNORECASE)
            if match:
                file_path = match.group(1)
            else:
                # Look for any word ending with a known data file extension
                for word in query.split():
                    clean_word = word.strip('\'",()[]{}*')
                    if clean_word.lower().endswith(('.csv', '.xlsx', '.json')):
                        file_path = clean_word
                        break
            
        return {
            "file_path": file_path,
            "query": query,
            "upstream_results": upstream_results
        }

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Load data, compute stats, generate charts, or fallback to text analysis and query LLM for insights."""
        file_path = plan.get("file_path")
        query = plan["query"]
        upstream_results = plan.get("upstream_results", {})
        
        stats = {}
        chart_paths = []
        row_count = 0
        
        if file_path and os.path.exists(file_path):
            # 1. Load and clean the data natively in Python
            df = load_and_clean_data(file_path)
            
            # 2. Compute numeric summaries (KPIs, correlations)
            stats = generate_summary_stats(df)
            row_count = stats.get("row_count", 0)
            
            # 3. Generate Visualizations natively in Python
            chart_paths = generate_charts(df)
            
            data_str = "Statistical Summary:\n" + json.dumps(stats, default=str)
        else:
            data_str = "Upstream Data for Analysis:\n" + json.dumps(upstream_results, default=str)
        
        # 4. Use LLM to detect trends and generate human-readable insights
        system_prompt = '''
        You are an expert Analyst. Review the provided data, statistical summaries, or upstream requirements.
        Detect trends, analyze requirements, identify anomalies, and provide actionable insights.
        You MUST output strict JSON matching exactly this schema:
        {
            "insights": ["insight 1", "insight 2"],
            "kpis": {"metric1": "value", "metric2": "value"}
        }
        '''
        
        user_prompt = f"User Request: {query}\n\n{data_str}"
        
        llm_response = await generate_json(system_prompt, user_prompt)
        
        # 5. Combine outputs
        final_result = {
            "insights": llm_response.get("insights", []),
            "kpis": llm_response.get("kpis", {}),
            "chart_paths": chart_paths,
            "row_count": row_count
        }
        
        # 6. Generate PDF Report for the Analysis
        from app.framework.tools.pdf_exporter import export_markdown_to_pdf
        import uuid
        
        md_report = f"# Data Analysis Report\n\n**Rows Processed:** {row_count}\n\n## Key Insights\n"
        for ins in final_result["insights"]:
            md_report += f"- {ins}\n"
        
        md_report += "\n## KPIs\n"
        for k, v in final_result["kpis"].items():
            md_report += f"- **{k}**: {v}\n"
            
        md_report += "\n## Generated Charts\n"
        for c in chart_paths:
            # Absolute paths won't embed directly in PDF without some local url mapping, but we list them
            md_report += f"- `{c}`\n"
            
        pdf_path = export_markdown_to_pdf(md_report, output_filename=f"analysis_{uuid.uuid4().hex[:8]}.pdf")
        final_result["pdf_path"] = pdf_path
        
        # Save analysis to memory
        mem_key = f"analysis_{os.path.basename(file_path)}" if file_path else "analysis_text_requirements"
        await self.memory.save(
            key=mem_key,
            data={"content": json.dumps(final_result), "metadata": {"type": "data_analysis"}},
            memory_type="long"
        )
        
        return final_result

    async def validate(self, result: Dict[str, Any]) -> bool:
        """Validate that insights were generated."""
        if not result.get("insights"):
            return False
        return True

    async def report(self, result: Dict[str, Any]) -> str:
        """Format the output for the orchestrator."""
        report = "Data Analysis Complete.\n"
        report += f"Rows Processed: {result.get('row_count')}\n\n"
        
        report += "Key Insights:\n"
        for insight in result.get("insights", []):
            report += f"- {insight}\n"
            
        report += "\nKPIs:\n"
        for k, v in result.get("kpis", {}).items():
            report += f"- {k}: {v}\n"
            
        report += "\nGenerated Charts:\n"
        for path in result.get("chart_paths", []):
            report += f"- {path}\n"
            
        return report
