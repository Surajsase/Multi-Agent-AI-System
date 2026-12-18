from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class SubTask(BaseModel):
    id: str
    description: str
    required_capabilities: List[str] = Field(default_factory=list)
    assigned_agent: Optional[str] = None
    dependencies: List[str] = Field(default_factory=list) # List of SubTask IDs
    status: str = "PENDING"
    result: Optional[Dict[str, Any]] = None

class TaskPlan(BaseModel):
    original_task: str
    subtasks: Dict[str, SubTask]
