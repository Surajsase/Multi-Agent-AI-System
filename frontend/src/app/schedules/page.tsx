"use client";

import React, { useState, useEffect } from "react";
import { useAuthStore } from "@/lib/store/auth";
import { useRouter } from "next/navigation";
import { Clock, Network, XCircle, PlayCircle, Webhook, Download, FileText } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function SchedulesPage() {
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [workflowOutputs, setWorkflowOutputs] = useState<Record<string, { pdfs: any[], timeline: any[] }>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { token, logout } = useAuthStore();
  const router = useRouter();

  const fetchData = async () => {
    if (!token) return;
    try {
      setLoading(true);

      // 1. Fetch Projects
      const projRes = await fetch("http://localhost:8000/api/v1/projects", {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (projRes.status === 401) { logout(); router.push("/login"); return; }
      if (!projRes.ok) throw new Error("Failed to fetch projects");
      const projects = await projRes.json();

      if (!projects || projects.length === 0) {
        setWorkflows([]);
        setLoading(false);
        return;
      }

      const projectId = projects[0].id;

      // 2. Fetch workflows
      const wfRes = await fetch(`http://localhost:8000/api/v1/workflows/project/${projectId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (!wfRes.ok) throw new Error("Failed to fetch workflows");
      const allWorkflows = await wfRes.json();

      // Show any workflow that has a cron/webhook
      const automations = allWorkflows.filter((wf: any) =>
        wf.is_scheduled ||
        wf.webhook_enabled ||
        (wf.cron_schedule && String(wf.cron_schedule).trim() !== "" && wf.cron_schedule !== "null")
      );
      setWorkflows(automations);

      // 3. For each scheduled workflow, fetch its specific outputs (PDFs + latest text execution)
      const outputMap: Record<string, { pdfs: any[], timeline: any[] }> = {};
      await Promise.all(
        automations.map(async (wf: any) => {
          try {
            const outRes = await fetch(`http://localhost:8000/api/v1/workflows/${wf.id}/outputs`, {
              headers: { Authorization: `Bearer ${token}` }
            });
            if (outRes.ok) {
              const data = await outRes.json();
              outputMap[wf.id] = {
                pdfs: data.pdfs || [],
                timeline: data.latest_timeline || []
              };
            }
          } catch (_) {
            outputMap[wf.id] = { pdfs: [], timeline: [] };
          }
        })
      );
      setWorkflowOutputs(outputMap);

    } catch (err: any) {
      console.error(err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };


  useEffect(() => {
    fetchData();
  }, [token]);

  const handleStopSchedule = async (workflowId: string, workflow: any) => {
    if (!token) return;
    try {
      const payload = { ...workflow, is_scheduled: false };
      const res = await fetch(`http://localhost:8000/api/v1/workflows/${workflowId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify(payload)
      });
      if (res.ok) fetchData();
      else alert("Failed to stop schedule.");
    } catch (e) { console.error(e); }
  };

  const handleDisableWebhook = async (workflowId: string, workflow: any) => {
    if (!token) return;
    try {
      const payload = { ...workflow, webhook_enabled: false, webhook_secret: null };
      const res = await fetch(`http://localhost:8000/api/v1/workflows/${workflowId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify(payload)
      });
      if (res.ok) fetchData();
      else alert("Failed to disable webhook.");
    } catch (e) { console.error(e); }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
  };

  const formatDate = (ts: number) => {
    return new Date(ts * 1000).toLocaleString();
  };

  if (loading) {
    return (
      <div className="p-8 max-w-7xl mx-auto h-full flex flex-col">
        <div className="animate-pulse space-y-8">
          <div className="h-12 w-1/3 bg-white/5 rounded"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="h-[200px] bg-white/5 rounded-xl"></div>
            <div className="h-[200px] bg-white/5 rounded-xl"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-7xl mx-auto animate-in fade-in duration-500 space-y-10">

      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold flex items-center gap-3 tracking-tight glow-text">
          <div className="p-2 bg-primary/10 rounded-xl border border-primary/20 shadow-[0_0_15px_rgba(80,37,208,0.2)]">
            <Clock className="w-8 h-8 text-primary" />
          </div>
          Schedules & Generated Files
        </h1>
        <p className="text-muted-foreground mt-2 text-lg">
          Manage automation triggers and download all AI-generated PDF reports.
        </p>
      </div>

      {error && (
        <div className="p-4 bg-red-500/10 border border-red-500/20 text-red-400 rounded-lg">{error}</div>
      )}

      {/* ── Scheduled Workflows Section ── */}
      <section>
        <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
          <Network className="w-5 h-5 text-primary" /> Scheduled Workflows
        </h2>

        {workflows.length === 0 ? (
          <div className="flex flex-col items-center justify-center p-10 glass-panel border-white/5 rounded-2xl text-center">
            <div className="p-4 bg-white/5 rounded-full mb-4">
              <Clock className="w-8 h-8 text-muted-foreground" />
            </div>
            <h3 className="text-lg font-medium text-white mb-2">No Scheduled Workflows</h3>
            <p className="text-muted-foreground max-w-md mx-auto mb-6 text-sm">
              Open any workflow in the builder, click Settings, toggle "Enable Cron Schedule", type a number of minutes, then Save.
            </p>
            <Button onClick={() => router.push("/workflows")} className="bg-primary hover:bg-primary/90 text-white shadow-[0_0_15px_rgba(80,37,208,0.3)]">
              Go to Workflow Builder
            </Button>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
            {workflows.map((wf) => (
              <Card key={wf.id} className="glass-panel border-white/10 overflow-hidden group relative">
                <div className="pointer-events-none absolute inset-0 bg-gradient-to-br from-primary/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
                <CardHeader className="border-b border-white/5 pb-4">
                  <CardTitle className="text-lg font-semibold flex items-center gap-2">
                    <Network className="w-5 h-5 text-primary" />
                    {wf.name}
                  </CardTitle>
                </CardHeader>
                <CardContent className="p-5 space-y-4">

                  {/* Cron */}
                  {wf.cron_schedule ? (
                    <div className="space-y-3 bg-black/20 p-4 rounded-xl border border-emerald-500/20 relative overflow-hidden">
                      <div className="absolute top-2 right-2">
                        <span className="relative flex h-3 w-3">
                          {wf.is_scheduled && <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>}
                          <span className={`relative inline-flex rounded-full h-3 w-3 ${wf.is_scheduled ? 'bg-emerald-500' : 'bg-gray-500'}`}></span>
                        </span>
                      </div>
                      <div className={`flex items-center gap-2 font-medium text-sm ${wf.is_scheduled ? 'text-emerald-400' : 'text-gray-400'}`}>
                        <Clock className="w-4 h-4" />
                        {wf.is_scheduled ? "Active Schedule" : "Schedule Paused"}
                      </div>
                      <div className="font-mono text-white bg-black/30 py-2 px-3 rounded-md border border-white/5 inline-block text-sm">
                        {wf.cron_schedule}
                      </div>
                      {wf.is_scheduled && (
                        <Button
                          variant="destructive" size="sm"
                          className="w-full bg-red-500/20 text-red-400 hover:bg-red-500 hover:text-white border border-red-500/30"
                          onClick={() => handleStopSchedule(wf.id, wf)}
                        >
                          <XCircle className="w-4 h-4 mr-2" /> Stop Schedule
                        </Button>
                      )}
                    </div>
                  ) : (
                    <div className="text-sm text-muted-foreground flex items-center gap-2 opacity-50">
                      <Clock className="w-4 h-4" /> No Cron Schedule
                    </div>
                  )}

                  {/* Webhook */}
                  {wf.webhook_enabled ? (
                    <div className="space-y-3 bg-black/20 p-4 rounded-xl border border-blue-500/20 relative overflow-hidden">
                      <div className="absolute top-2 right-2">
                        <span className="relative flex h-3 w-3">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
                          <span className="relative inline-flex rounded-full h-3 w-3 bg-blue-500"></span>
                        </span>
                      </div>
                      <div className="flex items-center gap-2 text-blue-400 font-medium text-sm">
                        <Webhook className="w-4 h-4" /> Webhook Active
                      </div>
                      <div className="text-xs font-mono text-muted-foreground bg-black/30 p-2 rounded-md border border-white/5 break-all">
                        http://localhost:8000/api/v1/workflows/trigger/{wf.webhook_secret}
                      </div>
                      <Button
                        variant="secondary" size="sm"
                        className="w-full bg-white/5 text-gray-300 hover:bg-red-500/20 hover:text-red-400 border border-white/10"
                        onClick={() => handleDisableWebhook(wf.id, wf)}
                      >
                        <XCircle className="w-4 h-4 mr-2" /> Disable Webhook
                      </Button>
                    </div>
                  ) : (
                    <div className="text-sm text-muted-foreground flex items-center gap-2 opacity-50">
                      <Webhook className="w-4 h-4" /> No Webhook
                    </div>
                  )}

                  <Button
                    variant="outline" className="w-full border-white/10 hover:bg-white/5 text-white"
                    onClick={() => router.push(`/workflows?workflowId=${wf.id}`)}
                  >
                    <PlayCircle className="w-4 h-4 mr-2 text-primary" /> Open in Builder
                  </Button>

                  {/* Render Execution Output Text if available */}
                  {(workflowOutputs[wf.id]?.timeline?.length > 0) && (
                    <div className="pt-4 border-t border-white/10">
                      <h4 className="text-sm font-medium text-muted-foreground mb-3 flex items-center gap-2">
                        <FileText className="w-4 h-4 text-emerald-400" /> Latest Execution Output
                      </h4>
                      <div className="space-y-3 max-h-60 overflow-y-auto pr-2 custom-scrollbar">
                        {workflowOutputs[wf.id].timeline.map((node: any, idx: number) => {
                          const nodeName = node.node || `Agent ${idx+1}`;
                          let report = node.output?.report;
                          if (!report && typeof node.output === 'object') report = node.output?.raw || "Completed.";
                          else if (!report) report = "Completed.";
                          return (
                            <div key={idx} className="bg-black/30 p-3 rounded-lg border border-white/5 text-xs text-gray-300">
                              <span className="font-semibold text-primary block mb-1">🤖 {nodeName}</span>
                              <div className="whitespace-pre-wrap">{String(report)}</div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* PDFs generated by this workflow's executions */}
                  {(workflowOutputs[wf.id]?.pdfs?.length > 0) && (
                    <div className="pt-4 border-t border-white/10">
                      <h4 className="text-sm font-medium text-muted-foreground mb-3 flex items-center gap-2">
                        <FileText className="w-4 h-4 text-red-400" /> Generated PDFs
                        <span className="text-xs bg-primary/20 text-primary border border-primary/30 px-1.5 py-0.5 rounded-full">
                          {workflowOutputs[wf.id].pdfs.length}
                        </span>
                      </h4>
                      <div className="space-y-2 max-h-40 overflow-y-auto pr-2 custom-scrollbar">
                        {workflowOutputs[wf.id].pdfs.map((doc: any, idx: number) => (
                          <div key={idx} className="flex items-center justify-between bg-black/20 p-2 rounded-lg border border-white/5 gap-2">
                            <div className="min-w-0">
                              <p className="text-xs text-gray-300 truncate" title={doc.name}>{doc.name}</p>
                              <p className="text-xs text-muted-foreground opacity-60">{formatFileSize(doc.size)} · {formatDate(doc.modified)}</p>
                            </div>
                            <a
                              href={doc.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="flex items-center gap-1 text-xs text-primary hover:text-white bg-primary/10 hover:bg-primary transition-colors px-2 py-1 rounded border border-primary/20 flex-shrink-0"
                            >
                              <Download className="w-3.5 h-3.5" />
                            </a>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </section>

    </div>
  );
}
