import os
import shutil
from typing import List
from uuid import UUID
from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.workspace import models, schemas

async def upload_document(db: AsyncSession, project_id: UUID, user_id: UUID, file: UploadFile) -> models.Document:
    uploads_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "outputs", "documents", str(project_id)))
    os.makedirs(uploads_dir, exist_ok=True)
    
    file_path = os.path.join(uploads_dir, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    relative_path = os.path.join("outputs", "documents", str(project_id), file.filename)
    
    doc = models.Document(
        name=file.filename,
        file_path=relative_path,
        project_id=project_id,
        uploaded_by=user_id
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return doc

async def get_documents(db: AsyncSession, project_id: UUID) -> List[models.Document]:
    result = await db.execute(select(models.Document).where(models.Document.project_id == project_id).order_by(models.Document.created_at.desc()))
    return result.scalars().all()

async def create_requirement(db: AsyncSession, project_id: UUID, user_id: UUID, req_in: schemas.RequirementCreate) -> models.Requirement:
    req = models.Requirement(
        title=req_in.title,
        description=req_in.description,
        project_id=project_id,
        created_by=user_id
    )
    db.add(req)
    await db.commit()
    await db.refresh(req)
    return req

async def get_requirements(db: AsyncSession, project_id: UUID) -> List[models.Requirement]:
    result = await db.execute(select(models.Requirement).where(models.Requirement.project_id == project_id).order_by(models.Requirement.created_at.desc()))
    return result.scalars().all()

async def update_requirement(db: AsyncSession, req_id: UUID, req_in: schemas.RequirementUpdate) -> models.Requirement:
    result = await db.execute(select(models.Requirement).where(models.Requirement.id == req_id))
    req = result.scalars().first()
    if not req:
        raise HTTPException(status_code=404, detail="Requirement not found")
        
    if req_in.title is not None:
        req.title = req_in.title
    if req_in.description is not None:
        req.description = req_in.description
    if req_in.status is not None:
        req.status = req_in.status
        
    await db.commit()
    await db.refresh(req)
    return req
