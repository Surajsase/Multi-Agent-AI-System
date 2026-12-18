"use client";

import React, { useState, useEffect } from "react";
import { MetricsDashboard } from "./components/MetricsDashboard";
import { LogFilters } from "./components/LogFilters";
import { LogsTimeline } from "./components/LogsTimeline";
import { KPICards } from "./components/KPICards";
import { TokenUsageChart } from "./components/TokenUsageChart";
import { CostBreakdownChart } from "./components/CostBreakdownChart";
import { LatencyHeatmap } from "./components/LatencyHeatmap";
import { LogFiltersState, MetricsResponse, PaginatedLogsResponse } from "./types";
import { Eye, Activity, DollarSign, Clock, ListFilter, RefreshCw } from "lucide-react";

interface TokenAnalyticsResponse {
  total_tokens: number;
  total_prompt_tokens: number;
  total_completion_tokens: number;
  total_cost_usd: number;
  by_agent: Array<{
    agent_name: string;
    total_tokens: number;
    prompt_tokens: number;
    completion_tokens: number;
    latency_ms: number;
    estimated_cost_usd: number;
    model_used?: string;
    execution_count: number;
  }>;
  by_model: Record<string, any>;
  daily_usage: Array<{
    date: string;
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
    estimated_cost_usd: number;
  }>;
}

export default function ObservabilityPage() {
  const [activeTab, setActiveTab] = useState<"overview" | "analytics" | "logs">("overview");

  const [filters, setFilters] = useState<LogFiltersState>({
    date_from: null,
    date_to: null,
    agent_id: null,
    workflow_id: null,
    status: null,
  });

  const [metrics, setMetrics] = useState<MetricsResponse | null>(null);
  const [tokenAnalytics, setTokenAnalytics] = useState<TokenAnalyticsResponse | null>(null);
  const [logsResponse, setLogsResponse] = useState<PaginatedLogsResponse | null>(null);
  
  const [isLoadingMetrics, setIsLoadingMetrics] = useState(true);
  const [isLoadingAnalytics, setIsLoadingAnalytics] = useState(true);
  const [isLoadingLogs, setIsLoadingLogs] = useState(true);

  const getAuthToken = () => {
    try {
      const stored = localStorage.getItem("nexus-auth-storage");
      if (stored) return JSON.parse(stored).state.token;
    } catch (e) {}
    return null;
  };

  const fetchMetrics = async () => {
    setIsLoadingMetrics(true);
    const token = getAuthToken();
    try {
      const res = await fetch("http://localhost:8000/api/v1/observability/metrics", {
        headers: token ? { Authorization: `Bearer ${token}` } : {}
      });
      if (res.ok) {
        const data = await res.json();
        setMetrics(data);
      }
    } catch (error) {
      console.error("Failed to fetch metrics", error);
    } finally {
      setIsLoadingMetrics(false);
    }
  };

  const fetchTokenAnalytics = async () => {
    setIsLoadingAnalytics(true);
    const token = getAuthToken();
    try {
      const res = await fetch("http://localhost:8000/api/v1/observability/token-analytics", {
        headers: token ? { Authorization: `Bearer ${token}` } : {}
      });
      if (res.ok) {
        const data = await res.json();
        setTokenAnalytics(data);
      }
    } catch (error) {
      console.error("Failed to fetch token analytics", error);
    } finally {
      setIsLoadingAnalytics(false);
    }
  };

  const fetchLogs = async () => {
    setIsLoadingLogs(true);
    try {
      const queryParams = new URLSearchParams();
      queryParams.append("page", "1");
      queryParams.append("size", "50");
      
      if (filters.date_from) queryParams.append("date_from", filters.date_from);
      if (filters.date_to) queryParams.append("date_to", filters.date_to);
      if (filters.agent_id) queryParams.append("agent_id", filters.agent_id);
      if (filters.workflow_id) queryParams.append("workflow_id", filters.workflow_id);
      if (filters.status) queryParams.append("status", filters.status);

      const token = getAuthToken();
      const res = await fetch(`http://localhost:8000/api/v1/observability/logs?${queryParams.toString()}`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {}
      });
      if (res.ok) {
        const data = await res.json();
        setLogsResponse(data);
      }
    } catch (error) {
      console.error("Failed to fetch logs", error);
    } finally {
      setIsLoadingLogs(false);
    }
  };

  const refreshAll = () => {
    fetchMetrics();
    fetchTokenAnalytics();
    fetchLogs();
  };

  useEffect(() => {
    refreshAll();
    const interval = setInterval(refreshAll, 30000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    fetchLogs();
  }, [filters]);

  const avgLatencyMs = tokenAnalytics?.by_agent && tokenAnalytics.by_agent.length > 0
    ? Math.round(tokenAnalytics.by_agent.reduce((sum, a) => sum + (a.latency_ms / (a.execution_count || 1)), 0) / tokenAnalytics.by_agent.length)
    : 0;

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-3 tracking-tight text-white">
            <div className="p-2.5 bg-primary/20 border border-primary/30 rounded-xl">
              <Eye className="w-8 h-8 text-primary" />
            </div>
            Enterprise Observability
          </h1>
          <p className="text-muted-foreground mt-1 text-sm">
            Real-time token consumption, financial cost estimation, and node latency analytics.
          </p>
        </div>

        <button
          onClick={refreshAll}
          className="flex items-center gap-2 px-4 py-2 bg-white/5 hover:bg-white/10 border border-white/10 text-white rounded-xl text-sm font-medium transition-all"
        >
          <RefreshCw className="w-4 h-4" />
          <span>Refresh</span>
        </button>
      </div>

      {/* KPI Stat Cards */}
      <KPICards
        totalTokens={tokenAnalytics?.total_tokens || 0}
        totalCost={tokenAnalytics?.total_cost_usd || 0}
        avgLatencyMs={avgLatencyMs}
        successRate={metrics?.success_rate || 0}
      />

      {/* Nav Tabs */}
      <div className="flex items-center gap-2 border-b border-white/10 pb-3">
        <button
          onClick={() => setActiveTab("overview")}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all ${
            activeTab === "overview"
              ? "bg-primary text-primary-foreground shadow-lg shadow-primary/20"
              : "text-white/60 hover:text-white hover:bg-white/5"
          }`}
        >
          <Activity className="w-4 h-4" />
          <span>Overview</span>
        </button>

        <button
          onClick={() => setActiveTab("analytics")}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all ${
            activeTab === "analytics"
              ? "bg-primary text-primary-foreground shadow-lg shadow-primary/20"
              : "text-white/60 hover:text-white hover:bg-white/5"
          }`}
        >
          <DollarSign className="w-4 h-4" />
          <span>Cost &amp; Tokens</span>
        </button>

        <button
          onClick={() => setActiveTab("logs")}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all ${
            activeTab === "logs"
              ? "bg-primary text-primary-foreground shadow-lg shadow-primary/20"
              : "text-white/60 hover:text-white hover:bg-white/5"
          }`}
        >
          <ListFilter className="w-4 h-4" />
          <span>Execution Logs</span>
        </button>
      </div>

      {/* Tab Content */}
      {activeTab === "overview" && (
        <div className="space-y-8">
          <MetricsDashboard metrics={metrics} isLoading={isLoadingMetrics} />
          
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <CostBreakdownChart data={tokenAnalytics?.by_agent || []} />
            <LatencyHeatmap data={tokenAnalytics?.by_agent || []} />
          </div>
        </div>
      )}

      {activeTab === "analytics" && (
        <div className="space-y-8">
          <TokenUsageChart data={tokenAnalytics?.daily_usage || []} />
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <CostBreakdownChart data={tokenAnalytics?.by_agent || []} />
            <LatencyHeatmap data={tokenAnalytics?.by_agent || []} />
          </div>
        </div>
      )}

      {activeTab === "logs" && (
        <div className="space-y-6">
          <LogFilters filters={filters} onChange={setFilters} />
          <LogsTimeline logs={logsResponse?.items || []} isLoading={isLoadingLogs} />
        </div>
      )}
    </div>
  );
}
