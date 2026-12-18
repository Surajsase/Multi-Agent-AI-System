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

interface CostBreakdownChartProps {
  data: NodeTokenMetrics[];
}

export function CostBreakdownChart({ data }: CostBreakdownChartProps) {
  if (!data || data.length === 0) {
    return (
      <div className="glass-card rounded-2xl p-8 text-center text-white/40 text-sm">
        No agent cost metrics available yet.
      </div>
    );
  }

  const COLORS = ["#3b82f6", "#8b5cf6", "#ec4899", "#10b981", "#f59e0b", "#6366f1", "#14b8a6"];

  return (
    <div className="glass-card rounded-2xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-bold text-white">Estimated Cost Breakdown by Agent</h3>
          <p className="text-xs text-white/50">API cost per agent node across executions (USD)</p>
        </div>
      </div>

      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 25 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.05)" />
            <XAxis
              dataKey="agent_name"
              stroke="rgba(255,255,255,0.4)"
              fontSize={11}
              angle={-20}
              textAnchor="end"
              interval={0}
            />
            <YAxis
              stroke="rgba(255,255,255,0.4)"
              fontSize={12}
              tickFormatter={(v) => `$${v.toFixed(4)}`}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "rgba(15, 15, 25, 0.9)",
                borderColor: "rgba(255, 255, 25, 0.1)",
                borderRadius: "12px",
                backdropFilter: "blur(10px)",
                color: "#fff",
                fontSize: "12px"
              }}
              formatter={(val: any) => [`$${Number(val).toFixed(6)}`, "Estimated Cost"]}
            />
            <Bar dataKey="estimated_cost_usd" radius={[6, 6, 0, 0]}>
              {data.map((_, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
