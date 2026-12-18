"use client";

import React from "react";
import { LogFiltersState } from "../types";
import { Search, Filter, Calendar } from "lucide-react";

interface LogFiltersProps {
  filters: LogFiltersState;
  onChange: (filters: LogFiltersState) => void;
}

export function LogFilters({ filters, onChange }: LogFiltersProps) {
  const handleChange = (key: keyof LogFiltersState, value: string | null) => {
    onChange({ ...filters, [key]: value || null });
  };

  return (
    <div className="bg-card border border-border rounded-xl p-4 mb-6 flex flex-wrap gap-4 items-center">
      <div className="flex items-center gap-2 text-muted-foreground mr-2">
        <Filter className="w-4 h-4" />
        <span className="text-sm font-medium">Filters</span>
      </div>

      <div className="relative flex-1 min-w-[200px]">
        <select
          className="w-full bg-background border border-border rounded-lg pl-3 pr-10 py-2 text-sm appearance-none focus:outline-none focus:ring-2 focus:ring-primary/50 text-foreground"
          value={filters.status || ""}
          onChange={(e) => handleChange("status", e.target.value)}
        >
          <option value="">All Statuses</option>
          <option value="PENDING">Pending</option>
          <option value="RUNNING">Running</option>
          <option value="COMPLETED">Completed</option>
          <option value="FAILED">Failed</option>
          <option value="INFO">Info</option>
        </select>
        <div className="absolute inset-y-0 right-0 flex items-center px-2 pointer-events-none text-muted-foreground">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7"></path></svg>
        </div>
      </div>

      <div className="relative flex-1 min-w-[200px]">
        <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-muted-foreground">
          <Search className="w-4 h-4" />
        </div>
        <input
          type="text"
          placeholder="Workflow ID..."
          className="w-full bg-background border border-border rounded-lg pl-10 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 text-foreground"
          value={filters.workflow_id || ""}
          onChange={(e) => handleChange("workflow_id", e.target.value)}
        />
      </div>

      <div className="relative flex-1 min-w-[200px]">
        <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-muted-foreground">
          <Search className="w-4 h-4" />
        </div>
        <input
          type="text"
          placeholder="Agent ID..."
          className="w-full bg-background border border-border rounded-lg pl-10 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 text-foreground"
          value={filters.agent_id || ""}
          onChange={(e) => handleChange("agent_id", e.target.value)}
        />
      </div>
      
      <div className="relative flex-1 min-w-[150px]">
         <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-muted-foreground">
          <Calendar className="w-4 h-4" />
        </div>
        <input
          type="date"
          className="w-full bg-background border border-border rounded-lg pl-10 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 text-foreground [color-scheme:dark]"
          value={filters.date_from ? filters.date_from.split('T')[0] : ""}
          onChange={(e) => handleChange("date_from", e.target.value ? `${e.target.value}T00:00:00Z` : null)}
        />
      </div>
    </div>
  );
}
