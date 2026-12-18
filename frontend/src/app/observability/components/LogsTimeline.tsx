"use client";

import React from "react";
import { LogEntry } from "../types";
import { Server, User, Activity, AlertTriangle, CheckCircle, Info, Clock, ChevronRight, ChevronDown } from "lucide-react";
import { useState } from "react";

interface LogsTimelineProps {
  logs: LogEntry[];
  isLoading: boolean;
}

export function LogsTimeline({ logs, isLoading }: LogsTimelineProps) {
  const [expandedLog, setExpandedLog] = useState<string | null>(null);

  if (isLoading) {
    return (
      <div className="bg-card border border-border rounded-xl p-6">
        <div className="space-y-6 animate-pulse">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="flex gap-4">
              <div className="w-10 h-10 bg-muted rounded-full shrink-0"></div>
              <div className="space-y-2 flex-1">
                <div className="h-4 bg-muted rounded w-1/4"></div>
                <div className="h-3 bg-muted rounded w-1/2"></div>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (logs.length === 0) {
    return (
      <div className="bg-card border border-border rounded-xl p-12 text-center text-muted-foreground">
        <Server className="w-12 h-12 mx-auto mb-4 opacity-50" />
        <h3 className="text-lg font-medium text-foreground mb-1">No logs found</h3>
        <p>Try adjusting your filters to see more results.</p>
      </div>
    );
  }

  const getLogIcon = (type: string, status?: string | null) => {
    if (status === "FAILED") return <AlertTriangle className="w-5 h-5 text-red-500" />;
    if (status === "COMPLETED") return <CheckCircle className="w-5 h-5 text-green-500" />;
    if (type === "execution") return <Activity className="w-5 h-5 text-purple-500" />;
    if (type === "agent") return <User className="w-5 h-5 text-blue-500" />;
    return <Info className="w-5 h-5 text-gray-400" />;
  };

  const getLogBadge = (type: string) => {
    switch (type) {
      case "execution":
        return <span className="px-2 py-0.5 rounded text-xs font-medium bg-purple-500/10 text-purple-500 border border-purple-500/20">Workflow</span>;
      case "task":
        return <span className="px-2 py-0.5 rounded text-xs font-medium bg-orange-500/10 text-orange-500 border border-orange-500/20">Task</span>;
      case "agent":
        return <span className="px-2 py-0.5 rounded text-xs font-medium bg-blue-500/10 text-blue-500 border border-blue-500/20">Agent</span>;
      default:
        return null;
    }
  };

  return (
    <div className="bg-card border border-border rounded-xl overflow-hidden">
      <div className="p-4 border-b border-border bg-muted/30">
        <h3 className="font-medium text-foreground">Log Timeline</h3>
      </div>
      <div className="p-0">
        <div className="divide-y divide-border">
          {logs.map((log) => {
            const isExpanded = expandedLog === log.id;
            return (
              <div key={log.id} className="hover:bg-muted/30 transition-colors">
                <div 
                  className="p-4 flex gap-4 cursor-pointer" 
                  onClick={() => setExpandedLog(isExpanded ? null : log.id)}
                >
                  <div className="shrink-0 mt-1">
                    {getLogIcon(log.log_type, log.status)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between mb-1">
                      <div className="flex items-center gap-2">
                        {getLogBadge(log.log_type)}
                        <span className="font-medium text-sm text-foreground truncate">
                          {log.message || "Log Entry"}
                        </span>
                        {log.status && (
                          <span className={`text-xs px-2 py-0.5 rounded-full ${
                            log.status === 'FAILED' ? 'bg-red-500/10 text-red-500' : 
                            log.status === 'COMPLETED' ? 'bg-green-500/10 text-green-500' : 
                            'bg-muted text-muted-foreground'
                          }`}>
                            {log.status}
                          </span>
                        )}
                      </div>
                      <div className="flex items-center gap-2 text-xs text-muted-foreground shrink-0">
                        <Clock className="w-3 h-3" />
                        {new Date(log.created_at + (log.created_at.endsWith('Z') ? '' : 'Z')).toLocaleString()}
                        {isExpanded ? <ChevronDown className="w-4 h-4 ml-2" /> : <ChevronRight className="w-4 h-4 ml-2" />}
                      </div>
                    </div>
                    
                    <div className="text-xs text-muted-foreground flex gap-4 mt-2">
                      {log.workflow_id && <span>Workflow: <span className="font-mono text-[10px] bg-muted px-1 py-0.5 rounded">{log.workflow_id}</span></span>}
                      {log.agent_id && <span>Agent: <span className="font-mono text-[10px] bg-muted px-1 py-0.5 rounded">{log.agent_id}</span></span>}
                    </div>
                  </div>
                </div>
                
                {isExpanded && log.metadata && Object.keys(log.metadata).length > 0 && (
                  <div className="bg-background/50 p-4 border-t border-border/50 text-xs font-mono overflow-x-auto">
                    <pre className="text-muted-foreground">
                      {JSON.stringify(log.metadata, null, 2)}
                    </pre>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
