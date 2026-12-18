from typing import Optional, List
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class AgentBase(BaseModel):
    name: str
    description: Optional[str] = None
    model_name: str
    system_prompt: str
    capabilities: List[str] = []
    memory_enabled: bool = False
    status: str = "active"
    project_id: UUID

class AgentCreate(AgentBase):
    pass

class AgentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    model_name: Optional[str] = None
    system_prompt: Optional[str] = None
    capabilities: Optional[List[str]] = None
    memory_enabled: Optional[bool] = None
    status: Optional[str] = None

class AgentResponse(AgentBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    message: str

class DirectChatRequest(BaseModel):
    system_prompt: str
    message: str

class ChatResponse(BaseModel):
    response: str

class DebateRequest(BaseModel):
    topic: str
    agent_ids: List[str]
    max_turns: int = 4

class DebateTurn(BaseModel):
    agent_name: str
    message: str

class DebateResponse(BaseModel):
    transcript: List[DebateTurn]

class DebateSaveRequest(BaseModel):
    topic: str
    agent_ids: List[str]
    transcript: List[DebateTurn]

class DebateHistoryResponse(BaseModel):
    id: UUID
    topic: str
    agent_ids: List[str]
    transcript: List[DebateTurn]
    created_at: datetime

    class Config:
        from_attributes = True
