from pydantic import BaseModel
from typing import List, Dict, Optional

class AgentPerformanceMetric(BaseModel):
    agent_name: str
    total_tasks: int
    success_count: int
    failed_count: int
    avg_execution_time_seconds: Optional[float] = 0.0

class WorkflowPerformanceMetric(BaseModel):
    date: str
    execution_count: int

class StatusDistributionMetric(BaseModel):
    status: str
    count: int

class CostHeatmapMetric(BaseModel):
    date: str
    cost: float
    tokens: int
    intensity: float # normalized value 0-1 for heatmap

class KPIsMetric(BaseModel):
    totalAgents: int
    activeWorkflows: int
    runningTasks: int
    completedTasks: int
    failedTasks: int

class AnalyticsDashboardResponse(BaseModel):
    kpis: KPIsMetric
    agent_performance: List[AgentPerformanceMetric]
    workflow_performance: List[WorkflowPerformanceMetric]
    status_distribution: List[StatusDistributionMetric]
    cost_heatmap: List[CostHeatmapMetric]
