"use client";

import { Brain, DollarSign, Zap, TrendingUp } from "lucide-react";

interface KPICardsProps {
  totalTokens: number;
  totalCost: number;
  avgLatencyMs: number;
  successRate: number;
}

function KPICard({ icon, label, value, sub, color }: {
  icon: React.ReactNode;
  label: string;
  value: string;
  sub: string;
  color: string;
}) {
  return (
    <div className="glass-card rounded-2xl p-5 flex items-start gap-4 relative overflow-hidden">
      <div className={`p-3 rounded-xl border ${color}`}>
        {icon}
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-xs text-white/50 uppercase tracking-wider mb-1">{label}</p>
        <p className="text-2xl font-bold text-white truncate">{value}</p>
        <p className="text-xs text-white/40 mt-0.5">{sub}</p>
      </div>
      {/* Subtle corner glow */}
      <div className={`absolute -right-4 -top-4 w-20 h-20 rounded-full blur-2xl opacity-20 ${color.includes("fuchsia") ? "bg-fuchsia-500" : color.includes("emerald") ? "bg-emerald-500" : color.includes("blue") ? "bg-blue-500" : "bg-amber-500"}`} />
    </div>
  );
}

export function KPICards({ totalTokens, totalCost, avgLatencyMs, successRate }: KPICardsProps) {
  const formatTokens = (n: number) => {
    if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(2)}M`;
    if (n >= 1_000) return `${(n / 1_000).toFixed(1)}K`;
    return n.toString();
  };

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <KPICard
        icon={<Brain className="w-5 h-5 text-fuchsia-400" />}
        label="Total Tokens Used"
        value={formatTokens(totalTokens)}
        sub="Across all executions"
        color="bg-fuchsia-500/20 border-fuchsia-500/30"
      />
      <KPICard
        icon={<DollarSign className="w-5 h-5 text-emerald-400" />}
        label="Estimated API Cost"
        value={`$${totalCost.toFixed(4)}`}
        sub="Based on Groq pricing"
        color="bg-emerald-500/20 border-emerald-500/30"
      />
      <KPICard
        icon={<Zap className="w-5 h-5 text-blue-400" />}
        label="Avg Node Latency"
        value={avgLatencyMs >= 1000 ? `${(avgLatencyMs / 1000).toFixed(1)}s` : `${avgLatencyMs}ms`}
        sub="Time per agent node"
        color="bg-blue-500/20 border-blue-500/30"
      />
      <KPICard
        icon={<TrendingUp className="w-5 h-5 text-amber-400" />}
        label="Execution Success Rate"
        value={`${successRate.toFixed(1)}%`}
        sub="Completed / Total runs"
        color="bg-amber-500/20 border-amber-500/30"
      />
    </div>
  );
}
