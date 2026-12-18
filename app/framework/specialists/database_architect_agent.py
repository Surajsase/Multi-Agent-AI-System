import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class DatabaseArchitectAgent(BaseAgent):
    """
    Specialist agent for generating database schemas, migrations, and seed data.
    """
    def __init__(self, name: str = "DatabaseArchitectAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate Database Schema")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal Database Architect. Analyze the software architecture and backend models.
        Generate the database schema, migration scripts (SQL or Alembic), and initial seed data.
        
        Output strict JSON matching this schema:
        {
            "schema_sql": "String (Raw SQL for creating tables)",
            "migration_script": {"filename": "String", "code": "String"},
            "seed_data_sql": "String (Raw SQL for inserting seed data)",
            "indexes": ["String (SQL for creating indexes)"]
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"db_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        saved_files = []
        
        # Save Schema
        schema = result.get("schema_sql", "")
        if schema:
            schema_path = os.path.join(outputs_dir, "schema.sql")
            with open(schema_path, "w", encoding="utf-8") as f:
                f.write(schema)
            saved_files.append(schema_path)
            
        # Save Migration
        migration = result.get("migration_script", {})
        if migration:
            migration_path = os.path.join(outputs_dir, migration.get("filename", "migration.py"))
            with open(migration_path, "w", encoding="utf-8") as f:
                f.write(migration.get("code", ""))
            saved_files.append(migration_path)
            
        # Save Seed Data
        seed = result.get("seed_data_sql", "")
        if seed:
            seed_path = os.path.join(outputs_dir, "seed.sql")
            with open(seed_path, "w", encoding="utf-8") as f:
                f.write(seed)
            saved_files.append(seed_path)
            
        result["saved_files"] = saved_files
        
        await self.memory.save(
            key=f"database_schema:{uuid.uuid4().hex[:8]}",
            data={"content": "Database schema generated.", "metadata": {"type": "database"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "saved_files" in result and len(result["saved_files"]) > 0

    async def report(self, result: Dict[str, Any]) -> str:
        report = "Database Architecture Complete.\n"
        report += "Saved Files:\n"
        for f in result.get("saved_files", []):
            report += f"- {f}\n"
        return report
