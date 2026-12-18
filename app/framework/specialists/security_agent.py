import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class SecurityAgent(BaseAgent):
    """
    Specialist agent for Threat Modeling, Vulnerability Analysis, Dependency Scanning,
    and Secret Scanning configuration.
    """
    def __init__(self, name: str = "SecurityAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Perform security review.")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal Cyber Security Architect. Analyze the product requirements and architecture.
        Perform a Threat Model focusing on the OWASP Top 10.
        Generate security configuration scripts (e.g., GitHub Actions for dependency scanning or SAST).
        
        Output a strict JSON structure matching this Schema:
        {
            "threat_model_summary": "String",
            "vulnerabilities": [
                {"owasp_category": "String", "risk_level": "High|Medium|Low", "description": "String", "mitigation": "String"}
            ],
            "compliance_requirements": ["String"],
            "security_scripts": [
                {"filename": "String", "code": "String"}
            ]
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"security_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        saved_files = []
        
        for script in result.get("security_scripts", []):
            script_path = os.path.join(outputs_dir, script.get("filename", "sast.yml"))
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(script.get("code", ""))
            saved_files.append(script_path)
            
        result["saved_files"] = saved_files
        
        await self.memory.save(
            key=f"security:{result.get('threat_model_summary', 'model')[:15]}",
            data={"content": json.dumps(result), "metadata": {"type": "security"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "vulnerabilities" in result

    async def report(self, result: Dict[str, Any]) -> str:
        report = "Security Analysis Complete.\n"
        vulns = result.get('vulnerabilities', [])
        report += f"Identified {len(vulns)} potential vulnerabilities.\n"
        high_risk = len([v for v in vulns if v.get("risk_level") == "High"])
        report += f"High Risk Issues: {high_risk}\n"
        report += f"Generated {len(result.get('security_scripts', []))} security scripts.\n"
        return report
