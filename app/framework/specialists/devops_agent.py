import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class DevOpsAgent(BaseAgent):
    """
    Specialist agent for generating Infrastructure as Code (IaC), Dockerfiles, and CI/CD pipelines.
    Acts purely in an advisory/generation capacity.
    """
    def __init__(self, name: str = "DevOpsAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate infrastructure config.")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal DevOps Engineer. Based on the product/code context provided, generate the necessary Infrastructure as Code.
        Generate a Dockerfile, a docker-compose.yml, and a basic GitHub Actions CI/CD pipeline YAML.
        Output a strict JSON structure matching this Schema:
        {
            "dockerfile": "String",
            "docker_compose": "String",
            "github_actions_yaml": "String",
            "deployment_instructions": "String"
        }
        Do not wrap the file contents in markdown blocks, just provide the raw text inside the JSON strings.
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        # Save files to disk
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"devops_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        if result.get("dockerfile"):
            with open(os.path.join(outputs_dir, "Dockerfile"), "w", encoding="utf-8") as f:
                f.write(result["dockerfile"])
                
        if result.get("docker_compose"):
            with open(os.path.join(outputs_dir, "docker-compose.yml"), "w", encoding="utf-8") as f:
                f.write(result["docker_compose"])
                
        if result.get("github_actions_yaml"):
            os.makedirs(os.path.join(outputs_dir, ".github", "workflows"), exist_ok=True)
            with open(os.path.join(outputs_dir, ".github", "workflows", "ci.yml"), "w", encoding="utf-8") as f:
                f.write(result["github_actions_yaml"])
                
        result["outputs_dir"] = outputs_dir
        
        await self.memory.save(
            key=f"devops:{uuid.uuid4().hex[:8]}",
            data={"content": json.dumps(result), "metadata": {"type": "devops"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "dockerfile" in result

    async def report(self, result: Dict[str, Any]) -> str:
        report = "DevOps IaC Generation Complete.\n"
        report += f"Configuration files saved to: {result.get('outputs_dir')}\n"
        report += f"Instructions:\n{result.get('deployment_instructions')}\n"
        return report
