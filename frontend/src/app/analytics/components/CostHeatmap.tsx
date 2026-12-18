"use client";

import React from "react";
import { CostHeatmapMetric } from "../types";

export function CostHeatmap({ data }: { data: CostHeatmapMetric[] }) {
  if (!data || data.length === 0) {
    return <div className="flex h-64 items-center justify-center text-muted-foreground">No cost data available</div>;
  }

  // Generate color based on intensity (0.0 to 1.0)
  const getColor = (intensity: number) => {
    if (intensity === 0) return "bg-white/5";
    if (intensity < 0.25) return "bg-emerald-900";
    if (intensity < 0.5) return "bg-emerald-700";
    if (intensity < 0.75) return "bg-emerald-500";
    return "bg-emerald-400";
  };

  return (
    <div className="flex flex-col h-[300px] justify-center items-center w-full overflow-x-auto p-4">
      <div className="flex gap-2">
        {data.map((item, index) => (
          <div 
            key={index}
            title={`${item.date}\nTokens: ${item.tokens.toLocaleString()}\nCost: $${item.cost.toFixed(4)}`}
            className={`w-10 h-10 rounded-sm cursor-pointer border border-white/5 transition-transform hover:scale-110 ${getColor(item.intensity)}`}
          />
        ))}
      </div>
      <div className="mt-8 flex items-center gap-2 text-xs text-muted-foreground">
        <span>Less</span>
        <div className="w-3 h-3 rounded-sm bg-white/5 border border-white/5" />
        <div className="w-3 h-3 rounded-sm bg-emerald-900 border border-white/5" />
        <div className="w-3 h-3 rounded-sm bg-emerald-700 border border-white/5" />
        <div className="w-3 h-3 rounded-sm bg-emerald-500 border border-white/5" />
        <div className="w-3 h-3 rounded-sm bg-emerald-400 border border-white/5" />
        <span>More</span>
      </div>
    </div>
  );
}
