from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db
from app.auth.models import User
from app.common.dependencies import get_current_user
from app.workspace import schemas, service
from app.workflow.models import Workflow, WorkflowExecution

router = APIRouter(prefix="/workspace", tags=["Project Workspace"])

@router.post("/{project_id}/documents/upload", response_model=schemas.DocumentResponse)
async def upload_document(
    project_id: UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await service.upload_document(db, project_id, current_user.id, file)

@router.get("/{project_id}/documents", response_model=List[schemas.DocumentResponse])
async def list_documents(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await service.get_documents(db, project_id)

@router.post("/{project_id}/requirements", response_model=schemas.RequirementResponse)
async def create_requirement(
    project_id: UUID,
    req_in: schemas.RequirementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await service.create_requirement(db, project_id, current_user.id, req_in)

@router.get("/{project_id}/requirements", response_model=List[schemas.RequirementResponse])
async def list_requirements(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await service.get_requirements(db, project_id)

@router.put("/requirements/{req_id}", response_model=schemas.RequirementResponse)
async def update_requirement(
    req_id: UUID,
    req_in: schemas.RequirementUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await service.update_requirement(db, req_id, req_in)

@router.get("/{project_id}/workflows")
async def list_workflows(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Workflow).where(Workflow.project_id == project_id))
    return result.scalars().all()

@router.get("/{project_id}/executions")
async def list_executions(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Get workflows for this project
    wf_result = await db.execute(select(Workflow).where(Workflow.project_id == project_id))
    workflows = wf_result.scalars().all()
    wf_ids = [w.id for w in workflows]
    
    if not wf_ids:
        return []
        
    from app.execution.models import Execution
    exec_result = await db.execute(select(Execution).where(Execution.workflow_id.in_(wf_ids)).order_by(Execution.created_at.desc()))
    return exec_result.scalars().all()

@router.post("/{project_id}/deployments", response_model=schemas.DeploymentResponse)
async def create_deployment(
    project_id: UUID,
    dep_in: schemas.DeploymentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.workspace.models import Deployment
    db_deployment = Deployment(
        project_id=project_id,
        **dep_in.model_dump(exclude_unset=True)
    )
    db.add(db_deployment)
    await db.commit()
    await db.refresh(db_deployment)
    return db_deployment

@router.get("/{project_id}/deployments", response_model=List[schemas.DeploymentResponse])
async def list_deployments(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.workspace.models import Deployment
    result = await db.execute(select(Deployment).where(Deployment.project_id == project_id).order_by(Deployment.created_at.desc()))
    return result.scalars().all()

from pydantic import BaseModel
from typing import Optional
from fastapi import HTTPException
import os

async def _get_workspace_dir(project_id: UUID, db: AsyncSession) -> str:
    from app.workspace.models import Deployment
    result = await db.execute(
        select(Deployment)
        .where(Deployment.project_id == project_id)
        .order_by(Deployment.created_at.desc())
    )
    deployment = result.scalars().first()
    if not deployment or not deployment.repository_url:
        raise HTTPException(status_code=404, detail="No deployment found for this project")
    
    url = deployment.repository_url
    if url.startswith("file:///"):
        path = url[8:]
    elif url.startswith("file://"):
        path = url[7:]
    else:
        path = url
    
    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"Workspace directory {path} does not exist")
    return path

def _build_file_tree(dir_path: str, current_path: str = "") -> list:
    tree = []
    try:
        entries = os.listdir(dir_path)
    except Exception:
        return []
    
    dirs_list = []
    files_list = []
    for entry in entries:
        if entry in (".git", "node_modules", "__pycache__", ".next", "venv", ".vscode", "package-lock.json", "poetry.lock"):
            continue
        full_path = os.path.join(dir_path, entry)
        rel_path = os.path.join(current_path, entry).replace("\\", "/")
        if os.path.isdir(full_path):
            dirs_list.append((entry, rel_path, full_path))
        else:
            files_list.append((entry, rel_path))
            
    dirs_list.sort(key=lambda x: x[0].lower())
    files_list.sort(key=lambda x: x[0].lower())
    
    for entry, rel_path, full_path in dirs_list:
        tree.append({
            "name": entry,
            "path": rel_path,
            "is_dir": True,
            "children": _build_file_tree(full_path, rel_path)
        })
        
    for entry, rel_path in files_list:
        tree.append({
            "name": entry,
            "path": rel_path,
            "is_dir": False
        })
    return tree

@router.get("/{project_id}/files")
async def get_workspace_files(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    workspace_dir = await _get_workspace_dir(project_id, db)
    tree = _build_file_tree(workspace_dir)
    return {"files": tree, "workspace_dir": workspace_dir}

@router.get("/{project_id}/file")
async def get_workspace_file_content(
    project_id: UUID,
    path: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    workspace_dir = await _get_workspace_dir(project_id, db)
    safe_path = os.path.abspath(os.path.join(workspace_dir, path.lstrip("/")))
    if not safe_path.startswith(os.path.abspath(workspace_dir)):
        raise HTTPException(status_code=403, detail="Access denied")
        
    if not os.path.isfile(safe_path):
        raise HTTPException(status_code=404, detail="File not found")
        
    try:
        with open(safe_path, "r", encoding="utf-8") as f:
            content = f.read()
        return {"content": content, "path": path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class FileSaveRequest(BaseModel):
    path: str
    content: str

@router.post("/{project_id}/file")
async def save_workspace_file(
    project_id: UUID,
    file_in: FileSaveRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    workspace_dir = await _get_workspace_dir(project_id, db)
    safe_path = os.path.abspath(os.path.join(workspace_dir, file_in.path.lstrip("/")))
    if not safe_path.startswith(os.path.abspath(workspace_dir)):
        raise HTTPException(status_code=403, detail="Access denied")
        
    try:
        os.makedirs(os.path.dirname(safe_path), exist_ok=True)
        with open(safe_path, "w", encoding="utf-8") as f:
            f.write(file_in.content)
        return {"success": True, "path": file_in.path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class CodebaseChatRequest(BaseModel):
    message: str
    open_file_path: Optional[str] = None
    open_file_content: Optional[str] = None

@router.post("/{project_id}/chat")
async def chat_with_codebase(
    project_id: UUID,
    chat_in: CodebaseChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.framework.llm import generate_text
    workspace_dir = await _get_workspace_dir(project_id, db)
    
    files_list = []
    for root, _, files in os.walk(workspace_dir):
        for file in files:
            if file in ("package-lock.json", "poetry.lock", "db.sqlite3"):
                continue
            rel_path = os.path.relpath(os.path.join(root, file), workspace_dir).replace("\\", "/")
            if any(x in rel_path for x in ("node_modules", ".next", "__pycache__", "venv", ".git", ".vscode")):
                continue
            files_list.append(rel_path)
            
    files_summary = "\n".join([f"- {f}" for f in files_list[:50]])
    
    context_file_info = ""
    if chat_in.open_file_path and chat_in.open_file_content:
        context_file_info = f"\nCurrently open file: `{chat_in.open_file_path}`\n```\n{chat_in.open_file_content[:4000]}\n```"
        
    system_prompt = f"""You are Nexus Developer Assistant, a senior software architect and AI engineer. 
You are assisting the user with their generated project workspace code. 
Here is a list of files in the workspace:
{files_summary}
{context_file_info}

When responding:
1. Provide precise, production-grade answers, explanations, or code modifications.
2. If the user asks for code changes, provide the complete revised functions or components clearly labeled with Markdown code blocks.
3. Be helpful, clear, and focused on the code inside the workspace.
"""
    
    user_prompt = chat_in.message
    response = await generate_text(system_prompt, user_prompt)
    return {"response": response}


class ExportWorkspaceFileRequest(BaseModel):
    project_id: Optional[UUID] = None
    new_project_name: Optional[str] = None
    filename: str
    content: str

@router.post("/export")
async def export_workspace_file(
    export_in: ExportWorkspaceFileRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    import subprocess
    import uuid
    from app.auth.models import Project
    from app.workspace.models import Deployment
    
    project_id = export_in.project_id
    
    # 1. Create a new project if project_id is not specified
    if not project_id:
        if not export_in.new_project_name:
            raise HTTPException(status_code=400, detail="Either project_id or new_project_name must be provided")
        
        db_project = Project(
            name=export_in.new_project_name,
            description=f"Workspace generated from Coder Agent playground output for file {export_in.filename}",
            owner_id=current_user.id
        )
        db.add(db_project)
        await db.commit()
        await db.refresh(db_project)
        project_id = db_project.id
    else:
        # Check if project exists
        proj_res = await db.execute(select(Project).where(Project.id == project_id))
        db_project = proj_res.scalars().first()
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")

    # 2. Get or create deployment/workspace
    dep_res = await db.execute(
        select(Deployment)
        .where(Deployment.project_id == project_id)
        .order_by(Deployment.created_at.desc())
    )
    deployment = dep_res.scalars().first()
    
    if deployment:
        url = deployment.repository_url
        if not url:
            short_id = project_id.hex[:8]
            workspace_dir = os.path.abspath(os.path.join("outputs", "workspaces", short_id))
            workspace_dir_url = "file:///" + workspace_dir.replace('\\', '/')
            deployment.repository_url = workspace_dir_url
            db.add(deployment)
            await db.commit()
            await db.refresh(deployment)
        elif url.startswith("file:///"):
            workspace_dir = url[8:]
        elif url.startswith("file://"):
            workspace_dir = url[7:]
        else:
            workspace_dir = url
        workspace_dir = os.path.abspath(workspace_dir)
        os.makedirs(workspace_dir, exist_ok=True)
    else:
        # Create a new local workspace directory
        short_id = project_id.hex[:8]
        workspace_dir = os.path.abspath(os.path.join("outputs", "workspaces", short_id))
        os.makedirs(workspace_dir, exist_ok=True)
        
        # Run git init inside workspace
        try:
            subprocess.run(["git", "init"], cwd=workspace_dir, capture_output=True, check=True)
        except Exception:
            # Git not available or failed
            pass
            
        # Create deployment record
        workspace_dir_url = "file:///" + workspace_dir.replace('\\', '/')
        deployment = Deployment(
            project_id=project_id,
            provider="local",
            frontend_url="http://localhost:3001",
            backend_url="http://localhost:8001",
            admin_url="http://localhost:3001/admin",
            repository_url=workspace_dir_url,
            status="SUCCESS",
            logs="Workspace initialized via Coder Agent export."
        )
        db.add(deployment)
        await db.commit()
        await db.refresh(deployment)

    # 3. Write file into the workspace directory
    # Ensure filename is safe (no directory traversal)
    clean_filename = export_in.filename.replace("\\", "/")
    # Remove any leading slashes or parent directory indicators
    parts = [p for p in clean_filename.split("/") if p and p != ".."]
    if not parts:
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    safe_path = os.path.abspath(os.path.join(workspace_dir, *parts))
    if not safe_path.startswith(os.path.abspath(workspace_dir)):
        raise HTTPException(status_code=403, detail="Access denied")
        
    try:
        os.makedirs(os.path.dirname(safe_path), exist_ok=True)
        with open(safe_path, "w", encoding="utf-8") as f:
            f.write(export_in.content)
            
        # Run git add/commit if git repo is initialized
        if os.path.exists(os.path.join(workspace_dir, ".git")):
            try:
                subprocess.run(["git", "add", "."], cwd=workspace_dir, capture_output=True, check=True)
                subprocess.run(["git", "commit", "-m", f"Add {export_in.filename} via export"], cwd=workspace_dir, capture_output=True, check=True)
            except Exception:
                pass
                
        return {
            "success": True, 
            "project_id": project_id,
            "project_name": db_project.name,
            "filename": export_in.filename, 
            "workspace_dir": workspace_dir
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from fastapi.responses import FileResponse
import tempfile
import zipfile

@router.get("/{project_id}/download")
async def download_workspace(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    workspace_dir = await _get_workspace_dir(project_id, db)
    
    if not os.path.exists(workspace_dir):
        raise HTTPException(status_code=404, detail="Workspace directory not found")
        
    temp_zip = tempfile.NamedTemporaryFile(delete=False, suffix='.zip')
    temp_zip.close()
    
    with zipfile.ZipFile(temp_zip.name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(workspace_dir):
            for file in files:
                if file in (".git", "node_modules", "__pycache__", "venv"):
                    continue
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, workspace_dir)
                if any(x in rel_path for x in ["node_modules", ".git", "__pycache__"]):
                    continue
                zipf.write(file_path, rel_path)
                
    return FileResponse(
        path=temp_zip.name,
        filename=f"nexus_workspace_{project_id.hex[:8]}.zip",
        media_type='application/zip'
    )
