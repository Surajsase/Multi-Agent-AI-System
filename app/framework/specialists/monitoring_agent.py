import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class MonitoringAgent(BaseAgent):
    """
    Specialist agent for generating Monitoring and Observability configurations
    (e.g., Prometheus, Grafana, ELK stack).
    """
    def __init__(self, name: str = "MonitoringAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate Monitoring Configs")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal SRE / Observability Engineer. Analyze the software architecture.
        Generate the monitoring configurations, focusing on Prometheus (prometheus.yml) and Grafana (dashboards).
        
        Output strict JSON matching this schema:
        {
            "prometheus_yml": "String (Raw YAML content)",
            "grafana_dashboards": [
                {"filename": "String", "json_content": "String (Grafana Dashboard JSON string)"}
            ]
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"monitoring_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        saved_files = []
        
        # Save Prometheus config
        prom = result.get("prometheus_yml", "")
        if prom:
            prom_path = os.path.join(outputs_dir, "prometheus.yml")
            with open(prom_path, "w", encoding="utf-8") as f:
                f.write(prom)
            saved_files.append(prom_path)
            
        # Save Grafana dashboards
        for db in result.get("grafana_dashboards", []):
            db_path = os.path.join(outputs_dir, db.get("filename", "dashboard.json"))
            with open(db_path, "w", encoding="utf-8") as f:
                f.write(db.get("json_content", "{}"))
            saved_files.append(db_path)
            
        result["saved_files"] = saved_files
        
        await self.memory.save(
            key=f"monitoring_config:{uuid.uuid4().hex[:8]}",
            data={"content": "Monitoring configs generated.", "metadata": {"type": "monitoring"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "saved_files" in result and len(result["saved_files"]) > 0

    async def report(self, result: Dict[str, Any]) -> str:
        report = "Monitoring Configuration Complete.\n"
        report += "Saved Files:\n"
        for f in result.get("saved_files", []):
            report += f"- {f}\n"
        return report
