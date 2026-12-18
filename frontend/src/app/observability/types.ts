export interface LogEntry {
  id: string;
  log_type: 'execution' | 'task' | 'agent';
  workflow_id?: string | null;
  agent_id?: string | null;
  task_id?: string | null;
  status?: string | null;
  message?: string | null;
  created_at: string;
  metadata?: Record<string, any> | null;
}

export interface PaginatedLogsResponse {
  total: number;
  items: LogEntry[];
  page: number;
  size: number;
}

export interface MetricsResponse {
  total_executions: number;
  success_rate: number;
  total_errors: number;
  executions_by_status: Record<string, number>;
  avg_execution_time_seconds?: number | null;
}

export interface LogFiltersState {
  date_from: string | null;
  date_to: string | null;
  agent_id: string | null;
  workflow_id: string | null;
  status: string | null;
}
