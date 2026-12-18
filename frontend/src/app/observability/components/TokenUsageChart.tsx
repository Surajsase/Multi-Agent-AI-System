"use client";

import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";

interface DailyUsage {
  date: string;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  estimated_cost_usd: number;
}

interface TokenUsageChartProps {
  data: DailyUsage[];
}

export function TokenUsageChart({ data }: TokenUsageChartProps) {
  if (!data || data.length === 0) {
    return (
      <div className="glass-card rounded-2xl p-8 text-center text-white/40 text-sm">
        No token usage history recorded yet. Run a workflow to record metrics!
      </div>
    );
  }

  return (
    <div className="glass-card rounded-2xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-bold text-white">Daily Token Usage</h3>
          <p className="text-xs text-white/50">Prompt vs Completion token distribution over time</p>
        </div>
      </div>

      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id="colorPrompt" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.4}/>
                <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
              </linearGradient>
              <linearGradient id="colorCompletion" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#ec4899" stopOpacity={0.4}/>
                <stop offset="95%" stopColor="#ec4899" stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.05)" />
            <XAxis dataKey="date" stroke="rgba(255,255,255,0.4)" fontSize={12} tickLine={false} />
            <YAxis stroke="rgba(255,255,255,0.4)" fontSize={12} tickLine={false} tickFormatter={(v) => v >= 1000 ? `${(v/1000).toFixed(0)}k` : v} />
            <Tooltip
              contentStyle={{
                backgroundColor: "rgba(15, 15, 25, 0.9)",
                borderColor: "rgba(255, 255, 255, 0.1)",
                borderRadius: "12px",
                backdropFilter: "blur(10px)",
                color: "#fff",
                fontSize: "12px"
              }}
            />
            <Area type="monotone" dataKey="prompt_tokens" name="Prompt Tokens" stroke="#8b5cf6" fillOpacity={1} fill="url(#colorPrompt)" />
            <Area type="monotone" dataKey="completion_tokens" name="Completion Tokens" stroke="#ec4899" fillOpacity={1} fill="url(#colorCompletion)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
