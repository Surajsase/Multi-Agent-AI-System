import json
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class GitHubAgent(BaseAgent):
    """
    Specialist agent for handling version control operations, creating repositories,
    and pushing generated code to GitHub.
    """
    def __init__(self, name: str = "GitHubAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Push code to GitHub")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a GitHub Automation Expert. Analyze the generated codebase.
        For safety during this phase, we will mock the actual GitHub PyGithub push operations,
        but you must generate the exact Git commands and repository structure that would be executed.
        
        Output strict JSON matching this schema:
        {
            "repo_name": "String",
            "repo_description": "String",
            "git_commands": ["String"],
            "mocked_push_success": true
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        await self.memory.save(
            key=f"github_repo:{result.get('repo_name', 'unknown')}",
            data={"content": "GitHub Repository Mocked Push", "metadata": result},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "mocked_push_success" in result

    async def report(self, result: Dict[str, Any]) -> str:
        report = "GitHub Operations Complete.\n"
        report += f"Repository: {result.get('repo_name', 'unknown')}\n"
        report += "Git commands generated successfully.\n"
        return report
