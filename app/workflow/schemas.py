from typing import Optional, Dict, Any
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class WorkflowBase(BaseModel):
    name: str
    description: Optional[str] = None
    definition: Dict[str, Any]
    project_id: UUID
    webhook_enabled: bool = False
    cron_schedule: Optional[str] = None
    is_scheduled: bool = False
    notify_email: Optional[str] = None

class WorkflowCreate(WorkflowBase):
    pass

class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    definition: Optional[Dict[str, Any]] = None
    webhook_enabled: Optional[bool] = None
    cron_schedule: Optional[str] = None
    is_scheduled: Optional[bool] = None
    notify_email: Optional[str] = None

class WorkflowResponse(WorkflowBase):
    id: UUID
    webhook_secret: Optional[str] = None
    notify_email: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class CustomTemplateBase(BaseModel):
    name: str
    description: Optional[str] = None
    definition: Dict[str, Any]

class CustomTemplateCreate(CustomTemplateBase):
    pass

class CustomTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    definition: Optional[Dict[str, Any]] = None

class CustomTemplateResponse(CustomTemplateBase):
    id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
