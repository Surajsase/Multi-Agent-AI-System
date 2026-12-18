from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

class LogEntry(BaseModel):
    id: UUID
    log_type: str = Field(..., description="Type of log: 'execution', 'task', or 'agent'")
    workflow_id: Optional[UUID] = None
    agent_id: Optional[UUID] = None
    task_id: Optional[UUID] = None
    status: Optional[str] = None
    message: Optional[str] = None
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True

class PaginatedLogsResponse(BaseModel):
    total: int
    items: List[LogEntry]
    page: int
    size: int

class MetricsResponse(BaseModel):
    total_executions: int
    success_rate: float
    total_errors: int
    executions_by_status: Dict[str, int]
    avg_execution_time_seconds: Optional[float] = None

class NodeTokenMetrics(BaseModel):
    agent_name: str
    total_tokens: int
    prompt_tokens: int
    completion_tokens: int
    latency_ms: int
    estimated_cost_usd: float
    model_used: Optional[str] = None
    execution_count: int = 1

class DailyTokenUsage(BaseModel):
    date: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost_usd: float

class TokenAnalyticsResponse(BaseModel):
    total_tokens: int
    total_prompt_tokens: int
    total_completion_tokens: int
    total_cost_usd: float
    by_agent: List[NodeTokenMetrics]
    by_model: Dict[str, Dict[str, Any]]
    daily_usage: List[DailyTokenUsage]

