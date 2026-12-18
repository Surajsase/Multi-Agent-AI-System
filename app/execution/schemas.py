from typing import Optional, Dict, Any
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class ExecutionBase(BaseModel):
    workflow_id: UUID

class ExecutionCreate(ExecutionBase):
    input_data: Optional[Dict[str, Any]] = None

class ExecutionResponse(ExecutionBase):
    id: UUID
    status: str
    result: Optional[Dict[str, Any]] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TaskBase(BaseModel):
    execution_id: UUID
    agent_id: UUID
    input_data: Optional[Dict[str, Any]] = None

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id: UUID
    status: str
    output_data: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True
