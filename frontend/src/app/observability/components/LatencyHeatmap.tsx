"use client";

import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell } from "recharts";

interface NodeTokenMetrics {
  agent_name: string;
  total_tokens: number;
  prompt_tokens: number;
  completion_tokens: number;
  latency_ms: number;
  estimated_cost_usd: number;
  model_used?: string;
  execution_count: number;
}

interface LatencyHeatmapProps {
  data: NodeTokenMetrics[];
}

export function LatencyHeatmap({ data }: LatencyHeatmapProps) {
  if (!data || data.length === 0) {
    return (
      <div className="glass-card rounded-2xl p-8 text-center text-white/40 text-sm">
        No latency data recorded yet.
      </div>
    );
  }

  // Calculate average latency per node if multiple executions exist
  const formattedData = data.map((d) => ({
    ...d,
    avg_latency_ms: d.execution_count > 0 ? Math.round(d.latency_ms / d.execution_count) : d.latency_ms,
    avg_latency_sec: d.execution_count > 0 ? Number((d.latency_ms / d.execution_count / 1000).toFixed(1)) : Number((d.latency_ms / 1000).toFixed(1))
  })).sort((a, b) => b.avg_latency_ms - a.avg_latency_ms);

  const getHeatmapColor = (ms: number) => {
    if (ms > 30000) return "#ef4444"; // Red for > 30s
    if (ms > 15000) return "#f97316"; // Orange for > 15s
    if (ms > 5000) return "#eab308";  // Yellow for > 5s
    return "#10b981";                // Green for fast
  };

  return (
    <div className="glass-card rounded-2xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-bold text-white">Agent Latency & Bottleneck Heatmap</h3>
          <p className="text-xs text-white/50">Average execution time per agent node (Seconds)</p>
        </div>
        <div className="flex items-center gap-3 text-xs text-white/60">
          <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-emerald-500 inline-block"/> &lt; 5s</span>
          <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-amber-500 inline-block"/> 5s - 15s</span>
          <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-orange-500 inline-block"/> 15s - 30s</span>
          <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-red-500 inline-block"/> &gt; 30s</span>
        </div>
      </div>

      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={formattedData} layout="vertical" margin={{ top: 10, right: 30, left: 80, bottom: 10 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.05)" />
            <XAxis type="number" stroke="rgba(255,255,255,0.4)" fontSize={12} unit="s" />
            <YAxis type="category" dataKey="agent_name" stroke="rgba(255,255,255,0.6)" fontSize={11} width={80} />
            <Tooltip
              contentStyle={{
                backgroundColor: "rgba(15, 15, 25, 0.9)",
                borderColor: "rgba(255, 255, 25, 0.1)",
                borderRadius: "12px",
                backdropFilter: "blur(10px)",
                color: "#fff",
                fontSize: "12px"
              }}
              formatter={(val: any) => [`${val}s`, "Avg Execution Time"]}
            />
            <Bar dataKey="avg_latency_sec" radius={[0, 6, 6, 0]}>
              {formattedData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={getHeatmapColor(entry.avg_latency_ms)} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
