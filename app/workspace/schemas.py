from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class DocumentResponse(BaseModel):
    id: UUID
    name: str
    file_path: str
    project_id: UUID
    uploaded_by: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class RequirementCreate(BaseModel):
    title: str
    description: Optional[str] = None

class RequirementUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

class RequirementResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    status: str
    project_id: UUID
    created_by: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class DeploymentCreate(BaseModel):
    provider: Optional[str] = "local"
    frontend_url: Optional[str] = None
    backend_url: Optional[str] = None
    admin_url: Optional[str] = None
    repository_url: Optional[str] = None
    monitoring_url: Optional[str] = None
    status: Optional[str] = "PENDING"
    logs: Optional[str] = None

class DeploymentResponse(BaseModel):
    id: UUID
    project_id: UUID
    provider: str
    frontend_url: Optional[str]
    backend_url: Optional[str]
    admin_url: Optional[str]
    repository_url: Optional[str]
    monitoring_url: Optional[str]
    status: str
    logs: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
