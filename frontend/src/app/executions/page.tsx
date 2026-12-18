"use client";

import { ServerCog, Play, CheckCircle2, XCircle } from "lucide-react";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

const executions = [
  { id: "exec_178160", workflow: "Build E-Commerce API", status: "Completed", duration: "4m 12s", tokens: 12450 },
  { id: "exec_178161", workflow: "Audit Security Logs", status: "Failed", duration: "1m 04s", tokens: 3200 },
  { id: "exec_178162", workflow: "Generate Landing Page", status: "Running", duration: "0m 45s", tokens: 1800 },
];

export default function ExecutionsPage() {
  return (
    <div className="p-8">
      <header className="flex justify-between items-center mb-8">
        <div>
          <h2 className="text-3xl font-bold flex items-center space-x-2">
            <ServerCog className="text-primary w-8 h-8" />
            <span>Execution Logs</span>
          </h2>
          <p className="text-muted-foreground mt-1">Audit historical workflow runs, states, and telemetry.</p>
        </div>
      </header>

      <div className="glass-panel border-white/10 rounded-xl overflow-hidden shadow-2xl">
        <Table>
          <TableHeader className="bg-black/40 border-b border-white/10">
            <TableRow className="hover:bg-transparent">
              <TableHead className="text-muted-foreground font-medium w-[150px]">Session ID</TableHead>
              <TableHead className="text-muted-foreground font-medium">Workflow Goal</TableHead>
              <TableHead className="text-muted-foreground font-medium">Status</TableHead>
              <TableHead className="text-muted-foreground font-medium">Duration</TableHead>
              <TableHead className="text-muted-foreground font-medium text-right">Tokens Used</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {executions.map((exec) => (
              <TableRow key={exec.id} className="border-b border-white/5 hover:bg-white/5 cursor-pointer transition-colors">
                <TableCell className="font-mono text-xs text-muted-foreground">{exec.id}</TableCell>
                <TableCell className="font-medium text-foreground">{exec.workflow}</TableCell>
                <TableCell>
                  <div className="flex items-center space-x-2">
                    {exec.status === "Completed" && <CheckCircle2 className="w-4 h-4 text-emerald-400" />}
                    {exec.status === "Failed" && <XCircle className="w-4 h-4 text-destructive" />}
                    {exec.status === "Running" && <Play className="w-4 h-4 text-primary animate-pulse" />}
                    <span className={`text-sm font-medium ${
                      exec.status === "Completed" ? "text-emerald-400" :
                      exec.status === "Failed" ? "text-destructive" :
                      "text-primary"
                    }`}>
                      {exec.status}
                    </span>
                  </div>
                </TableCell>
                <TableCell className="text-muted-foreground">{exec.duration}</TableCell>
                <TableCell className="text-right font-mono text-xs text-muted-foreground">{exec.tokens.toLocaleString()}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}
