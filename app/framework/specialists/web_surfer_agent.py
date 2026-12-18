import asyncio
import json
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json
from app.framework.tools.browser import read_url

class WebSurferAgent(BaseAgent):
    """
    Specialist agent for navigating to specific URLs, bypassing simple blocks, and scraping content using Headless Chrome.
    """
    def __init__(self, name: str = "WebSurferAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        """Extract the URL to navigate to."""
        task = task_input.get("task", "")
        
        system_prompt = '''
        You are a Web Surfer Agent. Extract the primary URL from the user's task.
        If no URL is explicitly provided, output an empty string.
        Output JSON: {"url": "https://example.com"}
        '''
        res = await generate_json(system_prompt, f"Task: {task}")
        url = res.get("url", "")
        
        return {"original_task": task, "url": url}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Navigate to the URL and extract data."""
        url = plan.get("url")
        task = plan.get("original_task")
        
        if not url:
            return {"error": "No URL provided to surf.", "summary": ""}
            
        # Read the URL
        results = await read_url(url)
        content = results[0].get("content", "") if results else "Failed to load."
        
        # 2. Extract and Summarize using LLM
        system_prompt = '''
        You are an expert Web Scraper and Summarizer. Review the extracted markdown from the webpage.
        Answer the user's original task based ON THIS CONTENT ONLY. Do not hallucinate.
        You MUST output strict JSON matching exactly this schema:
        {
            "summary": "Detailed answer to the user's task based on the scraped content."
        }
        '''
        
        context_str = content[:30000] # Truncate to safely fit within LLM limit
        llm_response = await generate_json(system_prompt, f"Task: {task}\n\nWebpage Content:\n{context_str}")
        
        # Add the raw url back
        llm_response["url"] = url
        return llm_response

    async def validate(self, result: Dict[str, Any]) -> bool:
        """Validate the findings are not empty."""
        return bool(result.get("summary")) or bool(result.get("error"))

    async def report(self, result: Dict[str, Any]) -> str:
        """Format the findings."""
        if "error" in result:
            return f"Web Surfer Error: {result['error']}"
            
        url = result.get("url", "Unknown URL")
        summary = result.get("summary", "")
        
        report_str = f"🌐 Web Surfer Report for {url}\n\n"
        report_str += summary
        
        return report_str
