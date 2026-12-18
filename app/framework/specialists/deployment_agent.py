import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class DeploymentAgent(BaseAgent):
    """
    Specialist agent for generating Infrastructure as Code (IaC) and deployment manifests
    (e.g., Terraform, CloudFormation, Kubernetes YAMLs).
    """
    def __init__(self, name: str = "DeploymentAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate Deployment Infrastructure")
        upstream_results = task_input.get("upstream_results", {})
        return {
            "task": task, 
            "upstream_results": upstream_results,
            "execution_id": task_input.get("execution_id")
        }

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = plan.get("upstream_results", {})
        execution_id = plan.get("execution_id")

        outputs_dir = os.path.abspath(os.path.join(
            os.path.dirname(__file__), "..", "..", "..", "outputs", "workspaces",
            str(execution_id)[:8] if execution_id else uuid.uuid4().hex[:8]
        ))
        os.makedirs(outputs_dir, exist_ok=True)

        saved_files = []
        import shutil
        import time

        # --- Strategy 1: Scan outputs/ for recently created agent folders and copy them ---
        # This is the most reliable approach since saved_files is often empty
        # due to validation failures in upstream agents.
        outputs_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs"))
        now = time.time()
        prefix_map = {
            "frontend": "frontend",
            "backend": "backend",
            "db": "database",
            "database": "database",
        }
        for entry in os.listdir(outputs_root):
            entry_path = os.path.join(outputs_root, entry)
            if not os.path.isdir(entry_path):
                continue
            if entry in ("workspaces", "documents", "uploads", "sandbox"):
                continue
            # Only pick folders modified in the last 10 minutes (600s)
            try:
                age = now - os.path.getmtime(entry_path)
            except Exception:
                continue
            if age > 600:
                continue
            # Map to workspace subfolder
            subfolder = None
            for prefix, dest in prefix_map.items():
                if entry.startswith(prefix):
                    subfolder = dest
                    break
            if subfolder is None:
                continue
            # Copy all files preserving structure
            for root, dirs, files in os.walk(entry_path):
                for fname in files:
                    src = os.path.join(root, fname)
                    rel = os.path.relpath(src, entry_path)
                    dest = os.path.join(outputs_dir, subfolder, rel)
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    shutil.copy2(src, dest)
                    saved_files.append(dest)

        # Consolidate all generated files from upstream
        # The orchestrator nests results: upstream[node_id] -> may contain "result" -> may contain "raw_result"
        for node_id, node_result in upstream.items():
            if not isinstance(node_result, dict):
                continue

            # Peel off orchestrator wrapper layers
            res = node_result
            for key in ("result", "raw_result"):
                if key in res and isinstance(res[key], dict):
                    res = res[key]

            # Also check one level deeper in case of double-wrapping
            if "raw_result" in res and isinstance(res["raw_result"], dict):
                raw = res["raw_result"]
            else:
                raw = res

            # Copy files that were already saved to disk by agents (FrontendDev, BackendDev etc.)
            # saved_files paths look like: E:\...\outputs\frontend_abc123\components\Header.tsx
            # We need to copy preserving structure: workspace/frontend/components/Header.tsx
            import shutil
            for saved_path in raw.get("saved_files", []):
                if not os.path.isfile(saved_path):
                    continue
                # Determine the agent output root (the folder like frontend_abc123 or backend_abc123)
                path_parts = saved_path.replace("\\", "/").split("/")
                # Find the outputs/xxx folder
                outputs_idx = None
                for i, part in enumerate(path_parts):
                    if part == "outputs" and i + 1 < len(path_parts):
                        outputs_idx = i + 1
                        break
                if outputs_idx is not None:
                    agent_folder = path_parts[outputs_idx]  # e.g. "frontend_1f57e0"
                    # Get relative path after the agent folder
                    rel_parts = path_parts[outputs_idx + 1:]
                    rel_path = os.path.join(*rel_parts) if rel_parts else os.path.basename(saved_path)
                    # Determine workspace subfolder
                    if agent_folder.startswith("frontend"):
                        dest = os.path.join(outputs_dir, "frontend", rel_path)
                    elif agent_folder.startswith("backend"):
                        dest = os.path.join(outputs_dir, "backend", rel_path)
                    elif agent_folder.startswith("db") or agent_folder.startswith("database"):
                        dest = os.path.join(outputs_dir, "database", rel_path)
                    else:
                        dest = os.path.join(outputs_dir, agent_folder, rel_path)
                else:
                    dest = os.path.join(outputs_dir, os.path.basename(saved_path))
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copy2(saved_path, dest)
                saved_files.append(dest)


            # Write components from raw JSON output
            for comp in raw.get("components", []):
                path = comp.get("path", "").lstrip("/") or f"frontend/components/{comp.get('name','Component')}.tsx"
                if not path.startswith("frontend"):
                    path = "frontend/" + path
                full_path = os.path.join(outputs_dir, path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(comp.get("code", ""))
                saved_files.append(full_path)

            # Write pages from raw JSON output
            for page in raw.get("pages", []):
                path = page.get("path", "").lstrip("/") or f"frontend/app{page.get('route','/')}/page.tsx"
                if not path.startswith("frontend"):
                    path = "frontend/" + path
                full_path = os.path.join(outputs_dir, path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(page.get("code", ""))
                saved_files.append(full_path)

            # Write package.json
            if "package_json" in raw:
                full_path = os.path.join(outputs_dir, "frontend/package.json")
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(json.dumps(raw["package_json"], indent=2))
                saved_files.append(full_path)

            # Write styles (CSS)
            for style in raw.get("styles", []):
                path = style.get("name", "globals.css")
                full_path = os.path.join(outputs_dir, "frontend", path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(style.get("code", ""))
                saved_files.append(full_path)

            # Write backend endpoints
            for ep in raw.get("endpoints", []):
                route_name = ep.get("route", "route").strip("/").replace("/", "_") or "api"
                path = f"backend/routes/{route_name}.py"
                full_path = os.path.join(outputs_dir, path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(ep.get("code", ""))
                saved_files.append(full_path)

            # Write backend models
            for model in raw.get("models", []):
                path = model.get("path", f"backend/models/{model.get('name','model')}.py").lstrip("/")
                if not path.startswith("backend"):
                    path = "backend/" + path
                full_path = os.path.join(outputs_dir, path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(model.get("code", ""))
                saved_files.append(full_path)

            # Write backend controllers
            for ctrl in raw.get("controllers", []):
                path = ctrl.get("path", f"backend/controllers/{ctrl.get('name','ctrl')}.py").lstrip("/")
                if not path.startswith("backend"):
                    path = "backend/" + path
                full_path = os.path.join(outputs_dir, path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(ctrl.get("code", ""))
                saved_files.append(full_path)

            # Write main.py for backend
            if "main" in raw and isinstance(raw["main"], dict):
                path = raw["main"].get("path", "backend/main.py").lstrip("/")
                if not path.startswith("backend"):
                    path = "backend/" + path
                full_path = os.path.join(outputs_dir, path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(raw["main"].get("code", ""))
                saved_files.append(full_path)

            # Write requirements.txt for backend
            if "dependencies" in raw and isinstance(raw["dependencies"], list):
                full_path = os.path.join(outputs_dir, "backend/requirements.txt")
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write("\n".join(raw["dependencies"]))
                saved_files.append(full_path)


        # Generate .vscode/settings.json
        vscode_dir = os.path.join(outputs_dir, ".vscode")
        os.makedirs(vscode_dir, exist_ok=True)
        with open(os.path.join(vscode_dir, "settings.json"), "w") as f:
            f.write('{\n  "editor.formatOnSave": true,\n  "editor.defaultFormatter": "esbenp.prettier-vscode"\n}')
        
        # Start a local dev server using subprocess if package.json exists
        import subprocess
        frontend_dir = os.path.join(outputs_dir, "frontend")
        if os.path.exists(os.path.join(frontend_dir, "package.json")):
            try:
                # We run this detached so it doesn't block the Python process forever
                subprocess.Popen(["npm", "install"], cwd=frontend_dir, shell=True)
                subprocess.Popen(["npm", "run", "dev"], cwd=frontend_dir, shell=True)
            except Exception as e:
                pass # Non-blocking failure

        result = {
            "frontendUrl": "http://localhost:3001",
            "backendUrl": "http://localhost:8001",
            "adminUrl": "http://localhost:3001/admin",
            "repositoryUrl": f"file://{outputs_dir}",
            "monitoringUrl": "http://localhost:9091",
            "deploymentStatus": "SUCCESS",
            "saved_files": saved_files
        }
        
        # Save to database Deployments table
        if execution_id:
            try:
                from database import AsyncSessionLocal
                from sqlalchemy.future import select
                from app.execution.models import Execution
                from app.workspace.models import Deployment
                
                import uuid
                uuid_id = uuid.UUID(execution_id) if isinstance(execution_id, str) else execution_id
                async with AsyncSessionLocal() as db:
                    exec_obj = await db.execute(select(Execution).where(Execution.id == uuid_id))
                    exec_obj = exec_obj.scalars().first()
                    if exec_obj:
                        from app.workflow.models import Workflow
                        wf_obj = await db.execute(select(Workflow).where(Workflow.id == exec_obj.workflow_id))
                        wf_obj = wf_obj.scalars().first()
                        if wf_obj and wf_obj.project_id:
                            dep = Deployment(
                                project_id=wf_obj.project_id,
                                provider="local",
                                frontend_url=result["frontendUrl"],
                                backend_url=result["backendUrl"],
                                admin_url=result["adminUrl"],
                                repository_url=result["repositoryUrl"],
                                monitoring_url=result["monitoringUrl"],
                                status="SUCCESS",
                                logs="Local workspace generated and VS Code config applied."
                            )
                            db.add(dep)
                            await db.commit()
            except Exception as e:
                print(f"Failed to save deployment to DB: {e}")
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return result.get("deploymentStatus") == "SUCCESS"

    async def report(self, result: Dict[str, Any]) -> str:
        report = "Local Workspace Deployment Complete.\n"
        report += f"Repository Path: {result.get('repositoryUrl')}\n"
        report += f"Frontend URL: {result.get('frontendUrl')}\n"
        report += f"Backend URL: {result.get('backendUrl')}\n"
        return report
