"use client";

import { useQuery } from "@tanstack/react-query";
import { Card, CardContent } from "@/components/ui/card";
import { Activity, Bot, Network, CheckCircle2, XCircle } from "lucide-react";
import dynamic from "next/dynamic";
import { Skeleton } from "@/components/ui/Skeleton";

// Dynamically import Recharts to optimize initial page bundle size & Lighthouse score
const DashboardCharts = dynamic(() => import("./DashboardCharts"), {
  loading: () => (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 w-full animate-pulse">
      <div className="h-[380px] rounded-2xl border border-white/5 bg-white/[0.01] p-6 flex flex-col justify-between col-span-1 lg:col-span-2">
        <Skeleton className="h-6 w-1/4" />
        <Skeleton className="h-3/4 w-full" />
      </div>
      <div className="h-[380px] rounded-2xl border border-white/5 bg-white/[0.01] p-6 flex flex-col justify-between">
        <Skeleton className="h-6 w-1/3" />
        <Skeleton className="h-3/4 w-full" />
      </div>
      <div className="h-[380px] rounded-2xl border border-white/5 bg-white/[0.01] p-6 flex flex-col justify-between">
        <Skeleton className="h-6 w-1/3" />
        <Skeleton className="h-3/4 w-full" />
      </div>
    </div>
  ),
  ssr: false, // Disables server-side rendering for Recharts to prevent hydration warnings
});

// --- Real Data Fetcher --- //

const fetchAnalytics = async () => {
  let token = null;
  try {
    const stored = localStorage.getItem('nexus-auth-storage');
    if (stored) token = JSON.parse(stored).state.token;
  } catch (e) {}

  const res = await fetch("http://localhost:8000/api/v1/analytics/dashboard", {
    headers: token ? { Authorization: `Bearer ${token}` } : {}
  });
  if (!res.ok) throw new Error("Failed to fetch analytics");
  return res.json();
};

export default function ExecutiveDashboard() {
  const { data: analytics, isLoading } = useQuery({ queryKey: ["analytics"], queryFn: fetchAnalytics });
  
  const kpis = analytics?.kpis || {};
  
  // Map backend format to frontend chart format
  const trends = analytics?.workflow_performance?.map((w: any) => ({
    time: w.date.substring(5), // e.g. "MM-DD"
    executions: w.execution_count
  })) || [];
  
  const colors = ["var(--color-primary)", "#3b82f6", "#10b981", "#f59e0b", "#8b5cf6"];
  const utilization = analytics?.agent_performance?.map((a: any, i: number) => ({
    name: a.agent_name,
    tokens: a.total_tasks * 5000, // mock tokens based on real tasks for now
    color: colors[i % colors.length]
  })) || [];
  
  const costs = analytics?.cost_heatmap?.map((c: any) => ({
    date: c.date.substring(5),
    cost: c.cost,
    savings: c.cost * 0.3 // mock savings
  })) || [];

  return (
    <div className="p-8 space-y-8 animate-in fade-in duration-500 w-full max-w-7xl mx-auto">
      <header>
        <h2 className="text-3xl font-bold tracking-tight text-white">Executive Overview</h2>
        <p className="text-muted-foreground mt-1">Real-time platform telemetry and agent economics.</p>
      </header>

      {/* KPI Widget Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        <KPIWidget title="Total Agents" value={kpis?.totalAgents} icon={Bot} color="text-blue-400" loading={isLoading} />
        <KPIWidget title="Active Workflows" value={kpis?.activeWorkflows} icon={Network} color="text-primary" loading={isLoading} />
        <KPIWidget title="Running Tasks" value={kpis?.runningTasks} icon={Activity} color="text-yellow-400" loading={isLoading} />
        <KPIWidget title="Completed Tasks" value={kpis?.completedTasks} icon={CheckCircle2} color="text-emerald-400" loading={isLoading} />
        <KPIWidget title="Failed Tasks" value={kpis?.failedTasks} icon={XCircle} color="text-destructive" loading={isLoading} />
      </div>

      {/* Lazy Loaded Charts Section */}
      <DashboardCharts trends={trends} utilization={utilization} costs={costs} />
    </div>
  );
}

function KPIWidget({ title, value, icon: Icon, color, loading }: { title: string, value?: number, icon: any, color: string, loading: boolean }) {
  return (
    <Card className="glass-panel border-white/10 overflow-hidden relative group">
      <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
      <CardContent className="p-6">
        <div className="flex justify-between items-start">
          <div className="space-y-2">
            <p className="text-sm font-medium text-muted-foreground">{title}</p>
            {loading ? (
              <div className="h-8 w-16 bg-white/10 rounded animate-pulse" />
            ) : (
              <p className="text-3xl font-bold tracking-tight text-white">{value?.toLocaleString()}</p>
            )}
          </div>
          <div className={`p-3 rounded-xl bg-white/5 ${color} border border-white/5`}>
            <Icon className="w-5 h-5" />
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
