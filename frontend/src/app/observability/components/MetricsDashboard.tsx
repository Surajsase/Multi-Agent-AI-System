"use client";

import React from "react";
import { MetricsResponse } from "../types";
import { Activity, CheckCircle, XCircle, Clock } from "lucide-react";

interface MetricsDashboardProps {
  metrics: MetricsResponse | null;
  isLoading: boolean;
}

export function MetricsDashboard({ metrics, isLoading }: MetricsDashboardProps) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="bg-card border border-border rounded-xl p-6 h-32 animate-pulse">
            <div className="w-10 h-10 bg-muted rounded-full mb-4"></div>
            <div className="h-4 bg-muted rounded w-1/2 mb-2"></div>
            <div className="h-6 bg-muted rounded w-1/3"></div>
          </div>
        ))}
      </div>
    );
  }

  if (!metrics) return null;

  const formatTime = (seconds: number | null | undefined) => {
    if (!seconds) return "N/A";
    if (seconds < 60) return `${seconds.toFixed(1)}s`;
    return `${(seconds / 60).toFixed(1)}m`;
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <div className="bg-card border border-border rounded-xl p-6 relative overflow-hidden group hover:border-primary/50 transition-colors">
        <div className="absolute -right-4 -top-4 w-24 h-24 bg-primary/10 rounded-full blur-xl group-hover:bg-primary/20 transition-colors" />
        <div className="flex items-center justify-between mb-4 relative z-10">
          <h3 className="text-sm font-medium text-muted-foreground">Total Executions</h3>
          <div className="p-2 bg-primary/10 text-primary rounded-lg">
            <Activity className="w-4 h-4" />
          </div>
        </div>
        <div className="relative z-10">
          <div className="text-3xl font-bold text-foreground">{metrics.total_executions}</div>
        </div>
      </div>

      <div className="bg-card border border-border rounded-xl p-6 relative overflow-hidden group hover:border-green-500/50 transition-colors">
        <div className="absolute -right-4 -top-4 w-24 h-24 bg-green-500/10 rounded-full blur-xl group-hover:bg-green-500/20 transition-colors" />
        <div className="flex items-center justify-between mb-4 relative z-10">
          <h3 className="text-sm font-medium text-muted-foreground">Success Rate</h3>
          <div className="p-2 bg-green-500/10 text-green-500 rounded-lg">
            <CheckCircle className="w-4 h-4" />
          </div>
        </div>
        <div className="relative z-10">
          <div className="text-3xl font-bold text-foreground">{metrics.success_rate.toFixed(1)}%</div>
        </div>
      </div>

      <div className="bg-card border border-border rounded-xl p-6 relative overflow-hidden group hover:border-red-500/50 transition-colors">
        <div className="absolute -right-4 -top-4 w-24 h-24 bg-red-500/10 rounded-full blur-xl group-hover:bg-red-500/20 transition-colors" />
        <div className="flex items-center justify-between mb-4 relative z-10">
          <h3 className="text-sm font-medium text-muted-foreground">Total Errors</h3>
          <div className="p-2 bg-red-500/10 text-red-500 rounded-lg">
            <XCircle className="w-4 h-4" />
          </div>
        </div>
        <div className="relative z-10">
          <div className="text-3xl font-bold text-foreground">{metrics.total_errors}</div>
        </div>
      </div>

      <div className="bg-card border border-border rounded-xl p-6 relative overflow-hidden group hover:border-blue-500/50 transition-colors">
        <div className="absolute -right-4 -top-4 w-24 h-24 bg-blue-500/10 rounded-full blur-xl group-hover:bg-blue-500/20 transition-colors" />
        <div className="flex items-center justify-between mb-4 relative z-10">
          <h3 className="text-sm font-medium text-muted-foreground">Avg Duration</h3>
          <div className="p-2 bg-blue-500/10 text-blue-500 rounded-lg">
            <Clock className="w-4 h-4" />
          </div>
        </div>
        <div className="relative z-10">
          <div className="text-3xl font-bold text-foreground">{formatTime(metrics.avg_execution_time_seconds)}</div>
        </div>
      </div>
    </div>
  );
}
