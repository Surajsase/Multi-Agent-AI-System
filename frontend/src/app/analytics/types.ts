export interface AgentPerformanceMetric {
  agent_name: string;
  total_tasks: number;
  success_count: number;
  failed_count: number;
  avg_execution_time_seconds: number;
}

export interface WorkflowPerformanceMetric {
  date: string;
  execution_count: number;
}

export interface StatusDistributionMetric {
  status: string;
  count: number;
}

export interface CostHeatmapMetric {
  date: string;
  cost: number;
  tokens: number;
  intensity: number;
}

export interface AnalyticsDashboardResponse {
  agent_performance: AgentPerformanceMetric[];
  workflow_performance: WorkflowPerformanceMetric[];
  status_distribution: StatusDistributionMetric[];
  cost_heatmap: CostHeatmapMetric[];
}
