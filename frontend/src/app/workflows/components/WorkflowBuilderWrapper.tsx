"use client";

import { useCallback, useState, useRef, useEffect } from 'react';
import ReactFlow, {
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  Edge,
  Node,
  ReactFlowProvider,
  ReactFlowInstance
} from 'reactflow';
import 'reactflow/dist/style.css';
import { Activity, PlayCircle, Save, AlertTriangle, Upload, Settings2, History, X, CheckCircle2, XCircle, Clock } from "lucide-react";
import Sidebar from './Sidebar';
import CustomNode from './CustomNode';
import SettingsPanel from './SettingsPanel';
import { VoiceToSwarm } from './VoiceToSwarm';
import { useAuthStore } from '@/lib/store/auth';
import { AgentDialog } from '@/app/agents/components/AgentDialog';
import { ErrorBoundary } from '@/components/ui/ErrorBoundary';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

const nodeTypes = {
  orchestrator: CustomNode,
  research: CustomNode,
  writer: CustomNode,
  coder: CustomNode,
  analyst: CustomNode,
  aggregator: CustomNode,
  product_manager: CustomNode,
  ui_ux_designer: CustomNode,
  software_architect: CustomNode,
  frontend_developer: CustomNode,
  backend_developer: CustomNode,
  database_architect: CustomNode,
  qa: CustomNode,
  security: CustomNode,
  github: CustomNode,
  devops: CustomNode,
  deploy: CustomNode,
  monitoring: CustomNode,
  marketing: CustomNode,
  sales: CustomNode,
  critic: CustomNode,
  reflection: CustomNode,
  custom_agent: CustomNode,
  agent: CustomNode,
  webhook: CustomNode,
  api: CustomNode,
  logic: CustomNode,
  database: CustomNode
};

function WorkflowBuilder() {
  const reactFlowWrapper = useRef<HTMLDivElement>(null);
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [reactFlowInstance, setReactFlowInstance] = useState<ReactFlowInstance | null>(null);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  const [error, setError] = useState<string | null>(null);
  
  const { token } = useAuthStore();
  const [projectId, setProjectId] = useState<string | null>(null);
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [workflowName, setWorkflowName] = useState("My Workflow");
  const [showSettingsModal, setShowSettingsModal] = useState(false);
  const [showSaveTemplateModal, setShowSaveTemplateModal] = useState(false);
  const [templateName, setTemplateName] = useState("");
  const [templateDescription, setTemplateDescription] = useState("");
  const [webhookEnabled, setWebhookEnabled] = useState(false);
  const [webhookSecret, setWebhookSecret] = useState("");
  const [isScheduled, setIsScheduled] = useState(false);
  const [scheduleMinutes, setScheduleMinutes] = useState("");
  const [notifyEmail, setNotifyEmail] = useState("");
  
  // Custom Agent Creation state
  const [sidebarRefreshKey, setSidebarRefreshKey] = useState(0);
  const [saveAsCustomNode, setSaveAsCustomNode] = useState<Node | null>(null);
  const [isSavingCustomAgent, setIsSavingCustomAgent] = useState(false);

  // Execution History state
  const [showLogsPanel, setShowLogsPanel] = useState(false);
  const [executions, setExecutions] = useState<any[]>([]);
  const [selectedExecutionId, setSelectedExecutionId] = useState<string | null>(null);
  const [executionLogs, setExecutionLogs] = useState<any[]>([]);
  const [isLoadingLogs, setIsLoadingLogs] = useState(false);
  const [executionPrompt, setExecutionPrompt] = useState("");

  // Initialize Project
  useEffect(() => {
    if (!token) return;
    const initProject = async () => {
      try {
        const urlParams = new URLSearchParams(window.location.search);
        let pId = urlParams.get('projectId');
        let wId = urlParams.get('workflowId');

        if (!pId) {
          let projRes = await fetch("/api/v1/projects", {
            headers: { Authorization: `Bearer ${token}` }
          });
          
          if (!projRes.ok) {
             console.error("Failed to fetch projects, status:", projRes.status);
             setError("Failed to fetch projects. Backend might be unreachable.");
             return;
          }
          
          let projects = await projRes.json();
          
          if (!Array.isArray(projects) || projects.length === 0) {
            console.log("No projects found. Creating a default project...");
            const createProj = await fetch("/api/v1/projects", {
              method: "POST",
              headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
              body: JSON.stringify({ name: "Default Project", description: "Auto-generated" })
            });
            
            if (!createProj.ok) {
               console.error("Failed to create default project.");
               setError("Failed to initialize a default project.");
               return;
            }
            const newProj = await createProj.json();
            pId = newProj.id;
          } else {
            pId = projects[0].id;
          }
        }
        setProjectId(pId);
        
        // Load workflow
        if (wId) {
          setWorkflowId(wId);
          const wfRes = await fetch(`/api/v1/workflows/${wId}`, {
            headers: { Authorization: `Bearer ${token}` }
          });
          if (wfRes.ok) {
            const wf = await wfRes.json();
            setWorkflowName(wf.name || "My Workflow");
            setWebhookEnabled(wf.webhook_enabled || false);
            setWebhookSecret(wf.webhook_secret || "");
            setIsScheduled(wf.is_scheduled || false);
            setNotifyEmail(wf.notify_email || "");
            if (wf.cron_schedule && wf.cron_schedule.startsWith("*/") && wf.cron_schedule.endsWith(" * * * *")) {
              setScheduleMinutes(wf.cron_schedule.split(" ")[0].replace("*/", ""));
            } else {
              setScheduleMinutes("");
            }
            if (wf.definition?.nodes) setNodes(wf.definition.nodes);
            if (wf.definition?.edges) setEdges(wf.definition.edges);
          }
        } else {
          // Fallback to load any existing workflows for this project
          const wfRes = await fetch(`/api/v1/workflows/project/${pId}`, {
            headers: { Authorization: `Bearer ${token}` }
          });
          if (wfRes.ok) {
            const wfs = await wfRes.json();
            if (Array.isArray(wfs) && wfs.length > 0) {
              const wf = wfs[0];
              setWorkflowId(wf.id);
              setWorkflowName(wf.name || "My Workflow");
              setWebhookEnabled(wf.webhook_enabled || false);
              setWebhookSecret(wf.webhook_secret || "");
              setIsScheduled(wf.is_scheduled || false);
              setNotifyEmail(wf.notify_email || "");
              if (wf.cron_schedule && wf.cron_schedule.startsWith("*/") && wf.cron_schedule.endsWith(" * * * *")) {
                setScheduleMinutes(wf.cron_schedule.split(" ")[0].replace("*/", ""));
              } else {
                setScheduleMinutes("");
              }
              if (wf.definition?.nodes) setNodes(wf.definition.nodes);
              if (wf.definition?.edges) setEdges(wf.definition.edges);
            }
          }
        }
      } catch (e: any) {
        console.error("Project initialization error:", e);
        setError("Error connecting to backend: " + e.message);
      }
    };
    initProject();
  }, [token, setNodes, setEdges]);

  const onConnect = useCallback((params: Connection | Edge) => {
    setEdges((eds) => addEdge({ ...params, animated: true, style: { stroke: 'var(--color-primary)' } }, eds));
  }, [setEdges]);

  const onDragOver = useCallback((event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
  }, []);

  const onDrop = useCallback(
    (event: React.DragEvent<HTMLDivElement>) => {
      event.preventDefault();

      const type = event.dataTransfer.getData('application/reactflow');
      const label = event.dataTransfer.getData('application/label');
      const customDataStr = event.dataTransfer.getData('application/customData');

      if (typeof type === 'undefined' || !type || !reactFlowInstance || !reactFlowWrapper.current) {
        return;
      }

      const reactFlowBounds = reactFlowWrapper.current.getBoundingClientRect();
      const position = reactFlowInstance.project({
        x: event.clientX - reactFlowBounds.left,
        y: event.clientY - reactFlowBounds.top,
      });

      let customData = {};
      if (customDataStr) {
        try { customData = JSON.parse(customDataStr); } catch(e) {}
      }

      const newNode: Node = {
        id: `${type}-${Date.now()}`,
        type,
        position,
        data: { label: label || type, systemPrompt: '', tools: '', ...customData },
      };

      setNodes((nds) => nds.concat(newNode));
    },
    [reactFlowInstance, setNodes]
  );

  const onNodeClick = useCallback((_e: any, node: Node) => {
    setSelectedNode(node);
  }, []);

  const onPaneClick = useCallback(() => {
    setSelectedNode(null);
  }, []);

  const deleteNode = useCallback((id: string) => {
    setNodes((nds) => nds.filter((n) => n.id !== id));
    setEdges((eds) => eds.filter((e) => e.source !== id && e.target !== id));
    if (selectedNode?.id === id) {
      setSelectedNode(null);
    }
  }, [selectedNode, setNodes, setEdges]);

  const handleOpenSaveAsCustom = (node: Node) => {
    setSaveAsCustomNode(node);
  };

  const handleSaveNodeAsCustom = async (payload: any) => {
    if (!projectId) return;
    setIsSavingCustomAgent(true);
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }

    try {
      const res = await fetch("http://localhost:8000/api/v1/agents/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${activeToken}`
        },
        body: JSON.stringify({
          ...payload,
          project_id: projectId
        })
      });
      if (res.ok) {
        setSaveAsCustomNode(null);
        setSidebarRefreshKey(prev => prev + 1); // trigger sidebar refresh
      } else {
        console.error("Failed to save agent:", await res.text());
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsSavingCustomAgent(false);
    }
  };

  const updateNodeData = useCallback((id: string, data: any) => {
    setNodes((nds) =>
      nds.map((n) => {
        if (n.id === id) {
          n.data = data;
        }
        return n;
      })
    );
    if (selectedNode?.id === id) {
      setSelectedNode((prev) => prev ? { ...prev, data } : null);
    }
  }, [selectedNode, setNodes]);

  const validateWorkflow = () => {
    setError(null);
    if (nodes.length === 0) {
      setError("Workflow is empty.");
      return false;
    }
    
    // We no longer require an Orchestrator node because the native DAG engine handles arbitrary node connections.

    // Basic Cycle Detection (Topological Sort attempt)
    const adj: Record<string, string[]> = {};
    nodes.forEach(n => adj[n.id] = []);
    edges.forEach(e => {
      if (adj[e.source]) adj[e.source].push(e.target);
    });

    const visited = new Set<string>();
    const recStack = new Set<string>();

    const isCyclic = (nodeId: string): boolean => {
      if (!visited.has(nodeId)) {
        visited.add(nodeId);
        recStack.add(nodeId);

        for (const neighbor of adj[nodeId] || []) {
          if (!visited.has(neighbor) && isCyclic(neighbor)) return true;
          else if (recStack.has(neighbor)) return true;
        }
      }
      recStack.delete(nodeId);
      return false;
    };

    for (const node of nodes) {
      if (isCyclic(node.id)) {
        setError("Cycle detected. Workflows must be Directed Acyclic Graphs (DAG).");
        return false;
      }
    }

    return true;
  };

  const handleSave = async () => {
    if (!validateWorkflow()) return;
    
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) {
          activeToken = JSON.parse(stored).state.token;
        }
      } catch (e) {}
    }
    
    if (!activeToken) {
      setError("Authentication token is missing. Please open a new tab, log in, and come back here to save.");
      return;
    }
    if (!projectId) {
      setError("Project ID is missing. The project may not have loaded correctly.");
      return;
    }

    try {
      const backendUrl = "http://localhost:8000";
      const url = workflowId ? `${backendUrl}/api/v1/workflows/${workflowId}` : `${backendUrl}/api/v1/workflows`;
      const method = workflowId ? "PUT" : "POST";

      const payload: any = {
        name: workflowName,
        definition: { nodes, edges },
        webhook_enabled: webhookEnabled,
        cron_schedule: scheduleMinutes ? `*/${scheduleMinutes} * * * *` : "",
        is_scheduled: isScheduled,
        notify_email: notifyEmail || null
      };
      
      if (method === "POST") {
        payload.project_id = projectId;
      }

      const res = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${activeToken}` },
        body: JSON.stringify(payload)
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Failed to save workflow (Status ${res.status})`);
      }
      
      const data = await res.json();
      if (!workflowId) setWorkflowId(data.id);
      
      alert("Workflow saved successfully!");
      setError(null);
    } catch (e: any) {
      console.error("Save Workflow Error:", e);
      setError(e.message);
    }
  };

  const handleSaveTemplate = async () => {
    if (!validateWorkflow()) return;
    if (!templateName.trim()) {
      setError("Template name is required.");
      return;
    }

    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) {
          activeToken = JSON.parse(stored).state.token;
        }
      } catch (e) {}
    }
    
    if (!activeToken) {
      setError("Authentication token is missing. Please log in.");
      return;
    }

    try {
      const res = await fetch("http://localhost:8000/api/v1/workflows/custom-templates", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${activeToken}` },
        body: JSON.stringify({
          name: templateName,
          description: templateDescription,
          definition: { nodes, edges }
        })
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Failed to save template (Status ${res.status})`);
      }
      
      alert("Custom Template saved successfully! You can now use it from the Marketplace.");
      setShowSaveTemplateModal(false);
      setTemplateName("");
      setTemplateDescription("");
      setError(null);
    } catch (e: any) {
      console.error("Save Template Error:", e);
      setError(e.message);
    }
  };

  const fileInputRef = useRef<HTMLInputElement>(null);
  const [attachedFile, setAttachedFile] = useState<{name: string, path: string} | null>(null);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) {
          activeToken = JSON.parse(stored).state.token;
        }
      } catch (err) {}
    }
    
    try {
      const formData = new FormData();
      formData.append("file", file);
      
      const uploadRes = await fetch(`/api/v1/workspace/${projectId}/documents/upload`, {
        method: "POST",
        headers: { Authorization: `Bearer ${activeToken}` },
        body: formData
      });
      
      if (!uploadRes.ok) throw new Error("File upload failed");
      const uploadData = await uploadRes.json();
      setAttachedFile({ name: file.name, path: uploadData.file_path });
    } catch(err: any) {
      setError(err.message);
    }
  };

  const handleExecute = async () => {
    if (!workflowId) {
      setError("Please save the workflow first before executing.");
      return;
    }
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) {
          activeToken = JSON.parse(stored).state.token;
        }
      } catch (e) {}
    }

    try {
      const backendUrl = "http://localhost:8000";
      
      const inputData = {
         ...(attachedFile ? { file_path: attachedFile.path, original_name: attachedFile.name } : {}),
         ...(executionPrompt ? { prompt: executionPrompt } : {})
      };
      
      const res = await fetch(`${backendUrl}/api/v1/executions`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${activeToken}` },
        body: JSON.stringify({ 
           workflow_id: workflowId,
           input_data: inputData
        })
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Failed to start execution (${res.status})`);
      }
      const execution = await res.json();
      window.location.href = `/workflows/monitor/${execution.id}`;
    } catch (e: any) {
      setError(e.message);
    }
  };

  const handleGenerateWebhook = async () => {
    if (!workflowId) return alert("Save the workflow first.");
    let activeToken = token;
    try {
      const stored = localStorage.getItem('nexus-auth-storage');
      if (stored && !activeToken) activeToken = JSON.parse(stored).state.token;
      
      const res = await fetch(`http://localhost:8000/api/v1/workflows/${workflowId}/webhook/generate`, {
        method: "POST",
        headers: { Authorization: `Bearer ${activeToken}` }
      });
      if (res.ok) {
        const wf = await res.json();
        setWebhookSecret(wf.webhook_secret);
        setWebhookEnabled(true);
      }
    } catch(e) {}
  };

  const fetchExecutions = async () => {
    if (!workflowId) return;
    let activeToken = token;
    try {
      const stored = localStorage.getItem('nexus-auth-storage');
      if (stored && !activeToken) activeToken = JSON.parse(stored).state.token;
      
      const res = await fetch(`http://localhost:8000/api/v1/executions/workflow/${workflowId}`, {
        headers: { Authorization: `Bearer ${activeToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        setExecutions(data.sort((a: any, b: any) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()));
      }
    } catch(e) {
      console.error("Failed to load executions:", e);
    }
  };

  const fetchExecutionLogs = async (execId: string) => {
    setSelectedExecutionId(execId);
    setIsLoadingLogs(true);
    let activeToken = token;
    try {
      const stored = localStorage.getItem('nexus-auth-storage');
      if (stored && !activeToken) activeToken = JSON.parse(stored).state.token;
      
      const res = await fetch(`http://localhost:8000/api/v1/executions/${execId}/logs`, {
        headers: { Authorization: `Bearer ${activeToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        setExecutionLogs(data);
      }
    } catch(e) {
      console.error("Failed to load execution logs:", e);
    } finally {
      setIsLoadingLogs(false);
    }
  };

  const handleOpenLogsPanel = () => {
    setShowLogsPanel(true);
    fetchExecutions();
  };

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)] relative w-full">
      <header className="p-4 border-b border-white/10 glass-panel flex justify-between items-center z-10 relative">
        <div>
          <h2 className="text-xl font-bold flex items-center space-x-2 text-white">
            <Activity className="text-primary w-5 h-5 animate-pulse" />
            <span>Workflow Builder</span>
          </h2>
        </div>
        
        <div className="flex items-center space-x-3 flex-wrap gap-y-2">
          {error && (
            <div className="flex items-center text-red-400 text-sm bg-red-400/10 px-3 py-1.5 rounded-md border border-red-400/20">
              <AlertTriangle className="w-4 h-4 mr-2" />
              {error}
            </div>
          )}

          <VoiceToSwarm
            token={token}
            onGenerated={(newNodes, newEdges, wfName) => {
              setNodes(newNodes);
              setEdges(newEdges);
              setWorkflowName(wfName);
            }}
          />

          <button 
            onClick={() => setShowSettingsModal(true)}
            className="flex items-center space-x-2 bg-secondary/30 text-white px-3 py-1.5 rounded-md border border-white/10 hover:bg-white/10 transition-colors text-sm"
          >
            <Settings2 className="w-4 h-4" />
            <span>Settings</span>
          </button>

          <button 
            onClick={handleOpenLogsPanel}
            className="flex items-center space-x-2 bg-blue-500/20 text-blue-400 px-3 py-1.5 rounded-md border border-blue-500/30 hover:bg-blue-500 hover:text-white transition-colors text-sm font-medium shadow-[0_0_15px_rgba(59,130,246,0.3)]"
          >
            <History className="w-4 h-4" />
            <span>Execution Logs</span>
          </button>
          
          <button 
            onClick={handleSave}
            className="flex items-center space-x-2 bg-secondary/50 text-white px-3 py-1.5 rounded-md border border-white/10 hover:bg-white/10 transition-colors text-sm"
          >
            <Save className="w-4 h-4" />
            <span>Save Workflow</span>
          </button>
          
          <button 
            onClick={() => setShowSaveTemplateModal(true)}
            className="flex items-center space-x-2 bg-pink-500/20 text-pink-400 px-3 py-1.5 rounded-md border border-pink-500/30 hover:bg-pink-500 hover:text-white transition-colors text-sm font-medium shadow-[0_0_15px_rgba(236,72,153,0.3)]"
          >
            <Activity className="w-4 h-4" />
            <span>Save as Template</span>
          </button>
          
          <input type="file" ref={fileInputRef} className="hidden" onChange={handleFileUpload} />
          <button 
            onClick={() => fileInputRef.current?.click()}
            className="flex items-center space-x-2 bg-purple-500/20 text-purple-400 px-3 py-1.5 rounded-md border border-purple-500/30 hover:bg-purple-500 hover:text-white transition-colors text-sm font-medium shadow-[0_0_15px_rgba(168,85,247,0.3)]"
          >
            <Upload className="w-4 h-4" />
            <span className="truncate max-w-[150px]">{attachedFile ? `📎 ${attachedFile.name}` : "Upload Context File"}</span>
          </button>

          <div className="flex items-center space-x-2 bg-black/20 rounded-md border border-white/10 px-2 max-w-md">
             <Input 
                value={executionPrompt} 
                onChange={(e) => setExecutionPrompt(e.target.value)}
                placeholder="Enter prompt for the workflow..."
                className="bg-transparent border-none text-white text-sm h-8 w-64 focus-visible:ring-0 focus-visible:ring-offset-0"
             />
          </div>

          <button 
            onClick={handleExecute}
            className="flex items-center space-x-2 bg-primary/20 text-primary px-3 py-1.5 rounded-md border border-primary/30 hover:bg-primary hover:text-white transition-colors text-sm font-medium shadow-[0_0_15px_rgba(80,37,208,0.3)]"
          >
            <PlayCircle className="w-4 h-4" />
            <span>Execute Run</span>
          </button>
        </div>
      </header>
      
      <Dialog open={showSettingsModal} onOpenChange={setShowSettingsModal}>
        <DialogContent className="sm:max-w-[425px] bg-[#1e1e2d] border-white/10 text-white">
          <DialogHeader>
            <DialogTitle>Workflow Settings</DialogTitle>
            <DialogDescription className="text-gray-400">
              Configure automated triggers and schedules for this workflow.
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="flex items-center justify-between">
              <Label>Enable Cron Schedule</Label>
              <Switch checked={isScheduled} onCheckedChange={setIsScheduled} />
            </div>
            {isScheduled && (
              <div className="space-y-2">
                <Label>Run every X minutes:</Label>
                <div className="flex items-center gap-2">
                  <Input 
                    type="number"
                    min="1"
                    value={scheduleMinutes} 
                    onChange={e => setScheduleMinutes(e.target.value)} 
                    placeholder="e.g. 5" 
                    className="bg-black/20 border-white/10 w-24"
                  />
                  <span className="text-muted-foreground text-sm">minutes</span>
                </div>
                <div className="space-y-1 pt-2 p-3 bg-primary/10 rounded-lg border border-primary/20">
                  <p className="text-xs text-primary flex items-center gap-2">
                    <span>📧</span> After each run, results will be automatically emailed to your login email address.
                  </p>
                </div>
              </div>
            )}
            
            <hr className="border-white/10 my-2" />
            
            <div className="flex items-center justify-between">
              <Label>Enable Webhook Trigger</Label>
              <Switch checked={webhookEnabled} onCheckedChange={setWebhookEnabled} />
            </div>
            {webhookEnabled && (
              <div className="space-y-2">
                <div className="flex space-x-2">
                  <Input 
                    value={webhookSecret ? `http://localhost:8000/api/v1/workflows/trigger/${webhookSecret}` : "Save to generate"} 
                    readOnly 
                    className="bg-black/20 border-white/10 text-xs text-muted-foreground"
                  />
                  <Button variant="secondary" onClick={handleGenerateWebhook}>Generate</Button>
                </div>
                <p className="text-xs text-gray-500">POST requests to this URL will trigger the workflow. JSON payloads are passed as context.</p>
              </div>
            )}
          </div>
          <DialogFooter>
            <Button onClick={() => { setShowSettingsModal(false); handleSave(); }}>Save changes</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
      
      <Dialog open={showSaveTemplateModal} onOpenChange={setShowSaveTemplateModal}>
        <DialogContent className="sm:max-w-[425px] bg-[#1e1e2d] border-white/10 text-white">
          <DialogHeader>
            <DialogTitle>Save as Custom Template</DialogTitle>
            <DialogDescription className="text-gray-400">
              Save your current canvas configuration as a reusable template in the Marketplace.
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="space-y-2">
              <Label>Template Name</Label>
              <Input 
                value={templateName} 
                onChange={(e) => setTemplateName(e.target.value)}
                placeholder="e.g. My Special Pipeline"
                className="bg-black/20 border-white/10"
              />
            </div>
            <div className="space-y-2">
              <Label>Description</Label>
              <Textarea 
                value={templateDescription} 
                onChange={(e) => setTemplateDescription(e.target.value)}
                placeholder="What does this pipeline do?"
                className="bg-black/20 border-white/10"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowSaveTemplateModal(false)}>Cancel</Button>
            <Button onClick={handleSaveTemplate} className="bg-pink-600 hover:bg-pink-700">Save Template</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
      
      <div className="flex flex-1 overflow-hidden relative">
        <Sidebar projectId={projectId} refreshKey={sidebarRefreshKey} />
        
        <main className="flex-1 relative" ref={reactFlowWrapper}>
          <ErrorBoundary>
            <ReactFlow
              nodes={nodes}
              edges={edges}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              onConnect={onConnect}
              onInit={setReactFlowInstance}
              onDrop={onDrop}
              onDragOver={onDragOver}
              onNodeClick={onNodeClick}
              onPaneClick={onPaneClick}
              nodeTypes={nodeTypes}
              fitView
              className="bg-[#0b0b12]"
            >
              <Controls className="bg-card border-white/10 fill-white" />
              <MiniMap nodeStrokeColor="#5025d0" nodeColor="#1e1e2d" maskColor="rgba(0,0,0,0.8)" className="bg-card border-white/10 animate-fade-in" />
              <Background color="#ffffff" gap={24} size={1} style={{ opacity: 0.03 }} />
            </ReactFlow>
          </ErrorBoundary>
        </main>
        
        {selectedNode && (
          <SettingsPanel 
            node={selectedNode} 
            onUpdateNode={updateNodeData} 
            onDelete={deleteNode}
            onClose={() => setSelectedNode(null)} 
            onSaveAsCustom={handleOpenSaveAsCustom}
          />
        )}

        {/* Execution Logs Sliding Panel */}
        {showLogsPanel && (
          <div className="absolute top-0 right-0 h-full w-96 bg-[#151521] border-l border-white/10 shadow-2xl flex flex-col z-50 animate-in slide-in-from-right duration-300">
            <div className="p-4 border-b border-white/10 flex justify-between items-center bg-[#1a1a2e]">
              <h3 className="font-bold flex items-center gap-2">
                <History className="w-5 h-5 text-blue-400" />
                Execution Logs
              </h3>
              <button onClick={() => setShowLogsPanel(false)} className="text-muted-foreground hover:text-white transition-colors">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-6">
              {!workflowId ? (
                <div className="text-center text-muted-foreground text-sm mt-10">Save the workflow to view logs.</div>
              ) : executions.length === 0 ? (
                <div className="text-center text-muted-foreground text-sm mt-10">No execution history found. Run the workflow first!</div>
              ) : (
                <div className="space-y-4">
                  <div className="text-xs font-semibold text-white/50 uppercase tracking-wider mb-2">Past Runs</div>
                  <div className="flex flex-col gap-2 max-h-48 overflow-y-auto pr-2 custom-scrollbar">
                    {executions.map(exec => (
                      <button 
                        key={exec.id} 
                        onClick={() => fetchExecutionLogs(exec.id)}
                        className={`flex items-center justify-between p-2 rounded-lg text-sm text-left transition-colors border ${selectedExecutionId === exec.id ? 'bg-blue-500/20 border-blue-500/50 text-white' : 'bg-white/5 border-white/5 hover:bg-white/10 text-muted-foreground'}`}
                      >
                        <div className="flex items-center gap-2 truncate">
                          {exec.status === 'COMPLETED' ? <CheckCircle2 className="w-4 h-4 text-green-400 flex-shrink-0" /> : 
                           exec.status === 'FAILED' ? <XCircle className="w-4 h-4 text-red-400 flex-shrink-0" /> : 
                           <Clock className="w-4 h-4 text-yellow-400 flex-shrink-0" />}
                          <span className="truncate">{new Date(exec.created_at).toLocaleString()}</span>
                        </div>
                      </button>
                    ))}
                  </div>

                  {selectedExecutionId && (
                    <div className="pt-4 border-t border-white/10">
                      <div className="text-xs font-semibold text-white/50 uppercase tracking-wider mb-3">Agent Trace</div>
                      {isLoadingLogs ? (
                        <div className="text-center text-muted-foreground text-sm py-4">Loading trace...</div>
                      ) : executionLogs.length === 0 ? (
                        <div className="text-center text-muted-foreground text-sm py-4">No logs generated for this run.</div>
                      ) : (
                        <div className="space-y-3 relative before:absolute before:inset-0 before:ml-2 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-white/10 before:to-transparent">
                          {executionLogs.map((log, idx) => (
                            <div key={log.id} className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active">
                              <div className="flex items-center justify-center w-4 h-4 rounded-full border border-blue-500/50 bg-[#151521] group-[.is-active]:bg-blue-500 text-slate-500 group-[.is-active]:text-emerald-50 shadow shrink-0 z-10" />
                              <div className="w-[calc(100%-2rem)] md:w-[calc(50%-2rem)] p-3 rounded bg-white/5 border border-white/10 flex flex-col gap-1 ml-4 md:ml-0">
                                <div className="flex justify-between items-center">
                                  <span className="text-xs font-bold text-blue-400">{log.agent_name}</span>
                                  <span className="text-[10px] text-muted-foreground uppercase bg-white/5 px-1.5 rounded">{log.phase}</span>
                                </div>
                                <p className="text-xs text-slate-300 leading-relaxed break-words whitespace-pre-wrap">{log.message}</p>
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
      <AgentDialog
        open={!!saveAsCustomNode}
        onOpenChange={(open) => {
          if (!open) setSaveAsCustomNode(null);
        }}
        onSave={handleSaveNodeAsCustom}
        editingAgent={saveAsCustomNode ? {
          name: saveAsCustomNode.data.label || "",
          description: `Custom agent derived from ${saveAsCustomNode.data.label}`,
          model_name: "gpt-4o",
          system_prompt: saveAsCustomNode.data.systemPrompt || "You are a helpful assistant.",
          capabilities: saveAsCustomNode.data.tools ? saveAsCustomNode.data.tools.split(",").map((s: string) => s.trim()) : [],
          memory_enabled: false,
          status: "active"
        } : null}
        isLoading={isSavingCustomAgent}
      />
    </div>
  );
}

export default function WorkflowVisualizer() {
  return (
    <ReactFlowProvider>
      <WorkflowBuilder />
    </ReactFlowProvider>
  );
}
