"use client";

import React, { useState, useEffect } from "react";
import { BarChart3 } from "lucide-react";
import { useAuthStore } from "@/lib/store/auth";
import { useRouter } from "next/navigation";
import { AnalyticsDashboardResponse } from "./types";
import { AgentPerformanceChart } from "./components/AgentPerformanceChart";
import { WorkflowPerformanceChart } from "./components/WorkflowPerformanceChart";
import { StatusPieChart } from "./components/StatusPieChart";
import { CostHeatmap } from "./components/CostHeatmap";

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsDashboardResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const { token, logout } = useAuthStore();
  const router = useRouter();

  useEffect(() => {
    const fetchAnalytics = async () => {
      if (!token) return;
      
      try {
        const res = await fetch("http://localhost:8000/api/v1/analytics/dashboard", {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        if (res.status === 401) {
          logout();
          router.push("/login");
          return;
        }
        
        if (res.ok) {
          const json = await res.json();
          setData(json);
        }
      } catch (err) {
        console.error("Failed to fetch analytics", err);
      } finally {
        setLoading(false);
      }
    };

    fetchAnalytics();
  }, [token, logout, router]);

  if (loading) {
    return (
      <div className="p-8 max-w-7xl mx-auto h-full flex flex-col">
        <div className="animate-pulse space-y-8">
          <div className="h-12 w-1/3 bg-muted rounded"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="h-[350px] bg-muted rounded-xl"></div>
            <div className="h-[350px] bg-muted rounded-xl"></div>
            <div className="h-[350px] bg-muted rounded-xl"></div>
            <div className="h-[350px] bg-muted rounded-xl"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold flex items-center gap-3 tracking-tight">
          <div className="p-2 bg-primary/10 rounded-xl">
            <BarChart3 className="w-8 h-8 text-primary" />
          </div>
          Analytics Center
        </h1>
        <p className="text-muted-foreground mt-2 text-lg">
          Insights into agent performance, workflow executions, and token usage.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-card border border-border rounded-xl p-6 relative overflow-hidden group">
          <div className="absolute -right-10 -top-10 w-40 h-40 bg-purple-500/5 rounded-full blur-3xl" />
          <h3 className="text-lg font-medium mb-6 relative z-10">Workflow Performance</h3>
          <WorkflowPerformanceChart data={data?.workflow_performance || []} />
        </div>

        <div className="bg-card border border-border rounded-xl p-6 relative overflow-hidden group">
          <div className="absolute -right-10 -top-10 w-40 h-40 bg-blue-500/5 rounded-full blur-3xl" />
          <h3 className="text-lg font-medium mb-6 relative z-10">Agent Performance</h3>
          <AgentPerformanceChart data={data?.agent_performance || []} />
        </div>

        <div className="bg-card border border-border rounded-xl p-6 relative overflow-hidden group">
          <div className="absolute -right-10 -top-10 w-40 h-40 bg-green-500/5 rounded-full blur-3xl" />
          <h3 className="text-lg font-medium mb-6 relative z-10">Success vs Failure Rate</h3>
          <StatusPieChart data={data?.status_distribution || []} />
        </div>

        <div className="bg-card border border-border rounded-xl p-6 relative overflow-hidden group">
          <div className="absolute -right-10 -top-10 w-40 h-40 bg-emerald-500/5 rounded-full blur-3xl" />
          <h3 className="text-lg font-medium mb-6 relative z-10">Cost & Token Usage</h3>
          <CostHeatmap data={data?.cost_heatmap || []} />
        </div>
      </div>
    </div>
  );
}
