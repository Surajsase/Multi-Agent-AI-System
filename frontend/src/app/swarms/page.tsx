"use client";

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { io, Socket } from 'socket.io-client';
import { 
  Network, Play, CheckCircle2, Loader2, FileCode, X, 
  Terminal, ShieldAlert, Cpu, Layers, MessageSquareCode, 
  Sparkles, Check, Copy, Download, RefreshCw, Trash2, Archive
} from 'lucide-react';
import JSZip from 'jszip';
import { saveAs } from 'file-saver';
import { Button } from '@/components/ui/button';
import { useAuthStore } from '@/lib/store/auth';

interface Agent {
  id: string;
  name: string;
  is_system?: boolean;
}

const SYSTEM_AGENTS: Agent[] = [
  { id: 'sys-orchestrator', name: 'Orchestrator', is_system: true },
  { id: 'sys-product-manager', name: 'Product Manager', is_system: true },
  { id: 'sys-research', name: 'Research Agent', is_system: true },
  { id: 'sys-analyst', name: 'Analyst Agent', is_system: true },
  { id: 'sys-coder', name: 'Coder Agent', is_system: true },
  { id: 'sys-security', name: 'Security Agent', is_system: true },
  { id: 'sys-qa', name: 'QA Agent', is_system: true },
  { id: 'sys-devops', name: 'DevOps Agent', is_system: true },
  { id: 'sys-ui', name: 'UI Agent', is_system: true },
  { id: 'sys-marketing', name: 'Marketing Agent', is_system: true },
  { id: 'sys-writer', name: 'Writer Agent', is_system: true },
  { id: 'sys-aggregator', name: 'Aggregator Agent', is_system: true },
  { id: 'sys-web-surfer', name: 'Web Surfer Agent', is_system: true }
];

interface SwarmMessage {
  id: string;
  swarm_id: string;
  agent_id: string;
  agent_name: string;
  message: string;
  saved_files?: string[];
  timestamp: number;
}

interface SwarmStatus {
  swarm_id: string;
  active_agent_id: string | null;
  phase: 'THINKING' | 'WRITING' | 'COMPLETED' | 'FAILED' | 'IDLE';
  log: string;
}

function parseMessageContent(content: string) {
  if (!content) return [];
  const parts = content.split("```");
  return parts.map((part, index) => {
    if (index % 2 === 1) {
      const lines = part.split("\n");
      const firstLine = lines[0].trim();
      const firstWord = firstLine.split(" ")[0].toLowerCase();
      const languages = ["python", "javascript", "typescript", "html", "css", "json", "bash", "sh", "sql", "jsx", "tsx", "yaml", "yml", "xml", "markdown", "md"];
      const language = languages.includes(firstWord) ? firstWord : "";
      
      let filename = "";
      const filenameMatch = firstLine.match(/filename=["']?([^"'\s]+)["']?/);
      if (filenameMatch) {
          filename = filenameMatch[1];
      }

      // If language or any word was given on the first line, strip it
      const code = firstLine ? lines.slice(1).join("\n") : lines.join("\n");
      return {
        type: "code" as const,
        language: language || "text",
        filename,
        code: code.trim()
      };
    } else {
      return {
        type: "text" as const,
        text: part
      };
    }
  });
}

export default function SwarmsPage() {
  const { token } = useAuthStore();
  const [projects, setProjects] = useState<any[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>('');
  const [customAgents, setCustomAgents] = useState<Agent[]>([]);
  
  // Config
  const [topology, setTopology] = useState<'sequential' | 'round-robin' | 'hierarchical'>('sequential');
  const [selectedAgentIds, setSelectedAgentIds] = useState<string[]>(['sys-product-manager', 'sys-coder', 'sys-qa']);
  const [task, setTask] = useState('');
  const [steerableGateways, setSteerableGateways] = useState(false);
  
  // Human steering inputs
  const [pendingInput, setPendingInput] = useState<{ swarm_id: string, agent_name: string, last_response: string } | null>(null);
  const [feedbackText, setFeedbackText] = useState('');
  
  // Run state
  const [swarmId, setSwarmId] = useState<string | null>(null);
  const [isExecuting, setIsExecuting] = useState(false);
  const [status, setStatus] = useState<SwarmStatus>({
    swarm_id: '',
    active_agent_id: null,
    phase: 'IDLE',
    log: 'Configure and start the swarm.'
  });
  const [messages, setMessages] = useState<SwarmMessage[]>([]);
  const [terminalLogs, setTerminalLogs] = useState<string[]>([]);
  const [socket, setSocket] = useState<Socket | null>(null);
  const [copiedBlockIdx, setCopiedBlockIdx] = useState<string | null>(null);

  // History Tab
  const [activeTab, setActiveTab] = useState<'new' | 'history'>('new');
  const [pastRuns, setPastRuns] = useState<any[]>([]);
  const [loadingHistory, setLoadingHistory] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, status]);

  // Load custom agents
  const fetchCustomAgents = useCallback(async () => {
    if (!selectedProjectId) {
      setCustomAgents([]);
      return;
    }
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }
    if (!activeToken) return;

    try {
      const res = await fetch(`http://localhost:8000/api/v1/agents/project/${selectedProjectId}`, {
        headers: { Authorization: `Bearer ${activeToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data)) {
          setCustomAgents(data.map((a: any) => ({
            id: a.id,
            name: a.name,
            is_system: false
          })));
        }
      }
    } catch (err) {
      console.error("Error fetching custom agents:", err);
    }
  }, [selectedProjectId, token]);

  const fetchHistory = useCallback(async () => {
    if (!selectedProjectId) return;
    setLoadingHistory(true);
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }
    try {
      const res = await fetch(`http://localhost:8000/api/v1/swarm/project/${selectedProjectId}/runs`, {
        headers: { Authorization: `Bearer ${activeToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        setPastRuns(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingHistory(false);
    }
  }, [selectedProjectId, token]);

  const loadSwarmHistory = async (id: string) => {
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }
    try {
      const res = await fetch(`http://localhost:8000/api/v1/swarm/${id}/history`, {
        headers: { Authorization: `Bearer ${activeToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        setSwarmId(data.swarm_id);
        setTopology(data.topology as any);
        setTask(data.task);
        setMessages(data.history || []);
        setStatus({
          swarm_id: data.swarm_id,
          active_agent_id: null,
          phase: 'COMPLETED',
          log: `Viewing historical run: ${data.swarm_id.substring(0, 8)}`
        });
        setTerminalLogs([`[System] Loaded historical run: ${data.swarm_id}`]);
      }
    } catch (e) { console.error(e); }
  };

  const deleteSwarmRun = async (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }
    if (!activeToken) return;

    try {
      const res = await fetch(`http://localhost:8000/api/v1/swarm/${id}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${activeToken}` }
      });
      if (res.ok) {
        setPastRuns(prev => prev.filter(r => r.swarm_id !== id));
        if (swarmId === id) {
          setSwarmId(null);
          setMessages([]);
          setStatus({
            swarm_id: '',
            active_agent_id: null,
            phase: 'IDLE',
            log: 'Configure and start the swarm.'
          });
          setActiveTab('new');
        }
      }
    } catch (err) {
      console.error(err);
    }
  };



  // Load projects
  useEffect(() => {
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }
    if (!activeToken) return;

    fetch("http://localhost:8000/api/v1/projects", {
      headers: { Authorization: `Bearer ${activeToken}` }
    })
      .then(res => res.json())
      .then(data => {
        if (Array.isArray(data)) {
          setProjects(data);
          if (data.length > 0) {
            setSelectedProjectId(data[0].id);
          }
        } else {
          console.error("Failed to load projects:", data);
          setProjects([]);
        }
      })
      .catch((err) => {
        console.error(err);
        setProjects([]);
      });
  }, [token]);

  // Refetch custom agents and history when project changes
  useEffect(() => {
    fetchCustomAgents();
    fetchHistory();
  }, [fetchCustomAgents, fetchHistory]);

  // Setup socket
  useEffect(() => {
    const newSocket = io('http://localhost:8000', {
      transports: ['websocket', 'polling']
    });

    newSocket.on('connect', () => {
      console.log('[Socket.IO] Swarm connected');
    });

    newSocket.on('swarm_log', (data: SwarmMessage) => {
      setMessages(prev => {
        if (prev.some(m => m.id === data.id)) return prev;
        return [...prev, data];
      });
      if (data.saved_files && data.saved_files.length > 0) {
        setTerminalLogs(prev => [
          ...prev,
          `[Workspace] ${data.agent_name} generated file(s): ${data.saved_files?.join(', ')}`
        ]);
      }
    });

    newSocket.on('swarm_status', (data: SwarmStatus) => {
      setStatus(data);
      if (data.log) {
        setTerminalLogs(prev => [...prev, `[System] ${data.log}`]);
      }
      if (data.phase === 'COMPLETED' || data.phase === 'FAILED') {
        setIsExecuting(false);
        setPendingInput(null);
      }
    });

    newSocket.on('swarm_input_required', (data: any) => {
      setPendingInput(data);
    });

    setSocket(newSocket);

    return () => {
      newSocket.disconnect();
    };
  }, []);

  const handleAgentToggle = (id: string) => {
    setSelectedAgentIds(prev => {
      if (prev.includes(id)) {
        if (prev.length <= 1) return prev; // Keep at least one agent
        return prev.filter(x => x !== id);
      }
      return [...prev, id];
    });
  };

  const handleLaunch = async () => {
    if (!selectedProjectId || !task.trim() || selectedAgentIds.length === 0) return;
    
    setIsExecuting(true);
    setPendingInput(null);
    setMessages([]);
    setTerminalLogs([`[System] Starting ${topology} collaborative swarm...`]);
    
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }

    try {
      const res = await fetch("http://localhost:8000/api/v1/swarm/execute", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${activeToken}`
        },
        body: JSON.stringify({
          project_id: selectedProjectId,
          task: task,
          agent_ids: selectedAgentIds,
          topology: topology,
          steerable_gateways: steerableGateways
        })
      });

      if (!res.ok) throw new Error("Failed to start swarm execution");
      const data = await res.json();
      setSwarmId(data.swarm_id);
    } catch (e: any) {
      setTerminalLogs(prev => [...prev, `[Error] ${e.message}`]);
      setIsExecuting(false);
    }
  };

  const handleSteerResponse = (action: 'approve' | 'steer' | 'abort') => {
    if (!socket || !pendingInput) return;
    socket.emit('swarm_input_response', {
      swarm_id: pendingInput.swarm_id,
      action: action,
      feedback: action === 'steer' ? feedbackText : ''
    });
    setPendingInput(null);
    setFeedbackText('');
  };

  const handleDownloadWorkspace = async () => {
    let downloadUrl = "";
    if (swarmId) {
      downloadUrl = `http://localhost:8000/api/v1/swarm/${swarmId}/download`;
    } else if (selectedProjectId) {
      downloadUrl = `http://localhost:8000/api/v1/workspace/${selectedProjectId}/download`;
    } else {
      alert("No active project workspace or swarm to download.");
      return;
    }

    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }

    try {
      const res = await fetch(downloadUrl, {
        headers: { Authorization: `Bearer ${activeToken}` }
      });
      
      if (!res.ok) {
        alert("Failed to download workspace. No files found.");
        return;
      }

      const blob = await res.blob();
      const safeTitle = (task || "swarm_workspace").substring(0, 30).replace(/[^a-z0-9]/gi, '_').toLowerCase();
      saveAs(blob, `nexus_${safeTitle}.zip`);
    } catch (e) {
      console.error("Failed to generate zip", e);
      alert("Failed to create zip folder.");
    }
  };

  return (
    <div className="flex h-screen bg-[#0b0b12] text-white overflow-hidden">
      {/* Configuration Sidebar */}
      <aside className="w-80 border-r border-white/10 bg-[#0c0c16] flex flex-col h-full overflow-y-auto p-5 space-y-6">
        <div>
          <h2 className="font-bold flex items-center text-lg gap-2 mb-3">
            <Network className="w-5 h-5 text-primary" />
            Swarm Interface
          </h2>
          <div className="flex bg-black/40 rounded-lg p-1 border border-white/5">
            <button
              onClick={() => setActiveTab('new')}
              className={`flex-1 text-xs font-medium py-1.5 rounded-md transition-all ${activeTab === 'new' ? 'bg-primary text-white shadow' : 'text-muted-foreground hover:text-white hover:bg-white/5'}`}
            >
              New Swarm
            </button>
            <button
              onClick={() => { setActiveTab('history'); fetchHistory(); }}
              className={`flex-1 text-xs font-medium py-1.5 rounded-md transition-all ${activeTab === 'history' ? 'bg-primary text-white shadow' : 'text-muted-foreground hover:text-white hover:bg-white/5'}`}
            >
              History
            </button>
          </div>
        </div>

        {/* Target Project */}
        <div className="space-y-1.5">
          <label className="block text-xs font-semibold text-white/70">Target Project</label>
          <select
            value={selectedProjectId}
            onChange={(e) => setSelectedProjectId(e.target.value)}
            disabled={isExecuting}
            className="w-full bg-black/40 border border-white/10 rounded-xl p-2.5 text-sm text-white focus:outline-none focus:ring-1 focus:ring-primary"
          >
            {projects.map((p) => (
              <option key={p.id} value={p.id} className="bg-[#0e0e16]">
                {p.name}
              </option>
            ))}
          </select>
        </div>

        {activeTab === 'new' ? (
          <>
        {/* Topology */}
        <div className="space-y-1.5">
          <label className="block text-xs font-semibold text-white/70">Swarm Topology</label>
          <div className="grid grid-cols-3 gap-2">
            <button
              onClick={() => setTopology('sequential')}
              disabled={isExecuting}
              className={`p-2 rounded-xl text-center border text-xs flex flex-col items-center justify-center gap-1 transition-all ${
                topology === 'sequential'
                  ? 'bg-primary/20 border-primary text-white shadow-[0_0_12px_rgba(80,37,208,0.25)]'
                  : 'border-white/5 bg-black/20 text-muted-foreground hover:bg-white/5 hover:text-white'
              }`}
            >
              <Layers className="w-4 h-4" />
              <span>Pipeline</span>
            </button>
            <button
              onClick={() => setTopology('round-robin')}
              disabled={isExecuting}
              className={`p-2 rounded-xl text-center border text-xs flex flex-col items-center justify-center gap-1 transition-all ${
                topology === 'round-robin'
                  ? 'bg-primary/20 border-primary text-white shadow-[0_0_12px_rgba(80,37,208,0.25)]'
                  : 'border-white/5 bg-black/20 text-muted-foreground hover:bg-white/5 hover:text-white'
              }`}
            >
              <MessageSquareCode className="w-4 h-4" />
              <span>Roundtable</span>
            </button>
            <button
              onClick={() => setTopology('hierarchical')}
              disabled={isExecuting}
              className={`p-2 rounded-xl text-center border text-xs flex flex-col items-center justify-center gap-1 transition-all ${
                topology === 'hierarchical'
                  ? 'bg-primary/20 border-primary text-white shadow-[0_0_12px_rgba(80,37,208,0.25)]'
                  : 'border-white/5 bg-black/20 text-muted-foreground hover:bg-white/5 hover:text-white'
              }`}
            >
              <Cpu className="w-4 h-4" />
              <span>Hierarchy</span>
            </button>
          </div>
        </div>

        {/* Human-in-the-Loop Steering Toggle */}
        <div className="bg-white/[0.02] border border-white/5 rounded-2xl p-4">
          <div className="flex items-center justify-between">
            <div className="space-y-0.5">
              <label className="text-xs font-semibold text-white">Steerable Swarm</label>
              <p className="text-[10px] text-muted-foreground">Pause for user feedback/steering</p>
            </div>
            <button
              type="button"
              onClick={() => setSteerableGateways(!steerableGateways)}
              disabled={isExecuting}
              className={`relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                steerableGateways ? 'bg-primary' : 'bg-white/10'
              }`}
            >
              <span
                className={`pointer-events-none inline-block h-4 w-4 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                  steerableGateways ? 'translate-x-4' : 'translate-x-0'
                }`}
              />
            </button>
          </div>
        </div>

        {/* Squad Selection */}
        <div className="space-y-2.5 flex-1 flex flex-col min-h-0">
          <div className="flex justify-between items-center">
            <label className="block text-xs font-semibold text-white/70">Select Squad Agents</label>
            <button
              onClick={fetchCustomAgents}
              disabled={isExecuting}
              className="text-[10px] text-primary hover:text-primary/80 transition-colors flex items-center gap-1 font-semibold"
            >
              <RefreshCw className="w-3 h-3" /> Refresh
            </button>
          </div>
          <div className="space-y-4 overflow-y-auto pr-1 flex-1 min-h-[160px] max-h-72">
            {/* System Agents Group */}
            <div className="space-y-1">
              <span className="text-[10px] uppercase font-bold tracking-wider text-white/40 block px-1 mb-1">System Agents</span>
              {SYSTEM_AGENTS.map((agent) => {
                const isChecked = selectedAgentIds.includes(agent.id);
                return (
                  <button
                    key={agent.id}
                    onClick={() => handleAgentToggle(agent.id)}
                    disabled={isExecuting}
                    className={`w-full text-left p-2 rounded-lg border text-xs flex items-center justify-between transition-all ${
                      isChecked
                        ? 'bg-white/5 border-white/20 text-white font-medium'
                        : 'bg-transparent border-transparent text-muted-foreground hover:text-white hover:bg-white/[0.02]'
                    }`}
                  >
                    <span>{agent.name}</span>
                    <div className={`w-3.5 h-3.5 rounded border flex items-center justify-center transition-all ${
                      isChecked ? 'bg-primary border-primary text-white' : 'border-white/20'
                    }`}>
                      {isChecked && <Check className="w-2.5 h-2.5 stroke-[3]" />}
                    </div>
                  </button>
                );
              })}
            </div>

            {/* Custom Agents Group */}
            <div className="space-y-1">
              <span className="text-[10px] uppercase font-bold tracking-wider text-white/40 block px-1 mb-1">Custom Agents</span>
              {customAgents.length === 0 ? (
                <p className="text-[10px] text-muted-foreground/50 italic px-1 pt-0.5">No custom agents found.</p>
              ) : (
                customAgents.map((agent) => {
                  const isChecked = selectedAgentIds.includes(agent.id);
                  return (
                    <button
                      key={agent.id}
                      onClick={() => handleAgentToggle(agent.id)}
                      disabled={isExecuting}
                      className={`w-full text-left p-2 rounded-lg border text-xs flex items-center justify-between transition-all ${
                        isChecked
                          ? 'bg-white/5 border-white/20 text-white font-medium'
                          : 'bg-transparent border-transparent text-muted-foreground hover:text-white hover:bg-white/[0.02]'
                      }`}
                    >
                      <span className="truncate max-w-[80%]">{agent.name}</span>
                      <div className={`w-3.5 h-3.5 rounded border flex items-center justify-center transition-all ${
                        isChecked ? 'bg-primary border-primary text-white' : 'border-white/20'
                      }`}>
                        {isChecked && <Check className="w-2.5 h-2.5 stroke-[3]" />}
                      </div>
                    </button>
                  );
                })
              )}
            </div>
          </div>
        </div>

        {/* Goal prompt */}
        <div className="space-y-1.5">
          <label className="block text-xs font-semibold text-white/70">Swarm Goal</label>
          <textarea
            value={task}
            onChange={(e) => setTask(e.target.value)}
            disabled={isExecuting}
            placeholder="Describe the overall goal for the agents (e.g. Build a calculator module)..."
            rows={4}
            className="w-full bg-black/40 border border-white/10 rounded-xl p-3 text-xs text-white focus:outline-none focus:ring-1 focus:ring-primary resize-none leading-relaxed"
          />
        </div>

        {/* Action button */}
        <Button
          onClick={handleLaunch}
          disabled={isExecuting || !task.trim() || selectedAgentIds.length === 0}
          className="w-full bg-primary hover:bg-primary/90 text-white h-11 rounded-xl shadow-[0_0_20px_rgba(80,37,208,0.3)] hover:shadow-[0_0_25px_rgba(80,37,208,0.4)] transition-all font-semibold flex items-center justify-center gap-2"
        >
          {isExecuting ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>Collaborating...</span>
            </>
          ) : (
            <>
              <Play className="w-4 h-4" />
              <span>Launch Swarm</span>
            </>
          )}
        </Button>
          </>
        ) : (
          <div className="flex-1 flex flex-col space-y-3 min-h-0">
            <h3 className="text-xs font-bold uppercase tracking-wider text-white/50 px-1">Past Swarm Runs</h3>
            {loadingHistory ? (
              <div className="flex justify-center p-4"><Loader2 className="w-4 h-4 animate-spin text-primary" /></div>
            ) : pastRuns.length === 0 ? (
              <p className="text-xs text-muted-foreground italic px-1">No past runs found for this project.</p>
            ) : (
              <div className="space-y-3 overflow-y-auto pr-1 flex-1">
                {pastRuns.map((run: any) => (
                  <div 
                    key={run.swarm_id} 
                    onClick={() => loadSwarmHistory(run.swarm_id)}
                    className="p-3 bg-black/20 hover:bg-white/[0.03] border border-white/5 hover:border-white/10 rounded-xl cursor-pointer transition-all space-y-2 group relative"
                  >
                    <button
                      onClick={(e) => deleteSwarmRun(e, run.swarm_id)}
                      className="absolute top-2 right-2 p-1.5 rounded-md bg-red-500/10 text-red-400 opacity-0 group-hover:opacity-100 hover:bg-red-500/20 transition-all z-10"
                      title="Delete Run"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                    <div className="flex justify-between items-start gap-2 pr-6">
                      <span className="text-xs font-medium text-white line-clamp-2 leading-relaxed">{run.task}</span>
                    </div>
                    <div className="flex flex-wrap items-center gap-2 mt-2">
                      <span className="text-[9px] font-mono bg-primary/10 text-primary px-1.5 py-0.5 rounded border border-primary/20">
                        {run.topology}
                      </span>
                      <span className="text-[9px] text-muted-foreground">
                        {new Date(run.created_at).toLocaleDateString()}
                      </span>
                      <span className="text-[9px] text-muted-foreground ml-auto bg-white/5 px-1.5 py-0.5 rounded">
                        {run.messages_count} msgs
                      </span>
                    </div>
                    <div className="flex flex-wrap gap-1 pt-1">
                      {run.agents.map((ag: string, i: number) => (
                        <span key={i} className="text-[9px] text-white/60 bg-black/40 px-1.5 py-0.5 rounded border border-white/5 truncate max-w-full">
                          {ag}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </aside>

      {/* Main Execution Arena */}
      <main className="flex-1 flex flex-col relative h-full min-w-0">
        {/* Status header */}
        <header className="p-4 border-b border-white/10 glass-panel flex items-center justify-between z-10 shrink-0">
          <div className="flex items-center gap-3">
            <div className={`p-2 rounded-xl border transition-all ${
              status.phase === 'THINKING' ? 'bg-blue-500/10 border-blue-500/30 text-blue-400' :
              status.phase === 'WRITING' ? 'bg-amber-500/10 border-amber-500/30 text-amber-400' :
              status.phase === 'COMPLETED' ? 'bg-green-500/10 border-green-500/30 text-green-400' :
              status.phase === 'FAILED' ? 'bg-red-500/10 border-red-500/30 text-red-400' :
              'bg-white/5 border-white/10 text-muted-foreground'
            }`}>
              <Sparkles className={`w-5 h-5 ${isExecuting ? 'animate-pulse' : ''}`} />
            </div>
            <div>
              <h3 className="font-semibold text-white flex items-center gap-1.5">
                Swarm Arena
                {isExecuting && (
                  <span className="w-1.5 h-1.5 rounded-full bg-primary animate-ping" />
                )}
              </h3>
              <p className="text-xs text-muted-foreground">{status.log}</p>
            </div>
          </div>
          <div className="flex gap-2 items-center">
            <Button 
              variant="outline" 
              size="sm" 
              className="bg-purple-500/10 border-purple-500/30 text-purple-400 hover:bg-purple-500/20 hover:text-purple-300 h-8 text-xs"
              onClick={handleDownloadWorkspace}
            >
              <Archive className="w-3.5 h-3.5 mr-1.5" />
              Download Zip
            </Button>
            <div className="text-xs font-mono bg-white/5 px-3 py-1.5 rounded-full border border-white/5">
              Topology: <span className="text-primary font-semibold capitalize">{topology}</span>
            </div>
          </div>
        </header>

        {/* Visual node flowchart (Pacing/Topology) */}
        {selectedAgentIds.length > 0 && (
          <div className="p-4 bg-[#0d0d17] border-b border-white/5 flex items-center gap-4 overflow-x-auto select-none min-h-[76px]">
            {selectedAgentIds.map((aId, idx) => {
              const name = [...SYSTEM_AGENTS, ...customAgents].find(x => x.id === aId)?.name || aId;
              const isActive = status.active_agent_id === aId;
              return (
                <React.Fragment key={aId}>
                  <div className={`px-4 py-2.5 rounded-xl border text-xs font-medium flex items-center gap-2 whitespace-nowrap transition-all duration-500 ${
                    isActive 
                      ? 'bg-primary/20 border-primary text-white shadow-[0_0_15px_rgba(80,37,208,0.4)] scale-105' 
                      : 'bg-black/40 border-white/10 text-muted-foreground'
                  }`}>
                    {isActive && <Loader2 className="w-3.5 h-3.5 animate-spin text-primary" />}
                    <span>{name}</span>
                  </div>
                  {idx < selectedAgentIds.length - 1 && (
                    <div className="h-0.5 w-6 bg-white/10 shrink-0" />
                  )}
                </React.Fragment>
              );
            })}
          </div>
        )}

        {/* Chat log & Console */}
        <div className="flex-1 flex overflow-hidden min-w-0">
          {/* Main Chat feed */}
          <div className="flex-1 overflow-y-auto p-6 space-y-6 min-w-0">
            {messages.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-muted-foreground">
                <Network className="w-16 h-16 opacity-10 mb-3" />
                <p className="text-sm">Collaborative dialogue will stream here in real-time.</p>
              </div>
            ) : (
              messages.map((msg, idx) => (
                <div key={msg.id} className="flex justify-start w-full min-w-0">
                  <div className="flex max-w-[90%] gap-3 flex-row w-full min-w-0">
                    <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary flex items-center justify-center text-white font-bold text-xs">
                      {msg.agent_name[0]}
                    </div>
                    <div className="bg-white/[0.03] border border-white/5 rounded-2xl p-4 flex-1 shadow-md min-w-0">
                      <div className="flex justify-between items-center mb-2">
                        <span className="font-semibold text-xs text-primary">{msg.agent_name}</span>
                        <span className="text-[10px] text-muted-foreground">Collaboration Node</span>
                      </div>
                      
                      {/* Parsed message code blocks */}
                      <div className="text-xs leading-relaxed font-sans space-y-2 text-[#d1d5db] w-full min-w-0">
                        {parseMessageContent(msg.message).map((part, pIdx) => {
                          if (part.type === 'text') {
                            return <div key={pIdx} className="whitespace-pre-wrap">{part.text}</div>;
                          }
                          
                          const blockKey = `${idx}-${pIdx}`;
                          const isCopied = copiedBlockIdx === blockKey;
                          
                          return (
                            <div key={pIdx} className="bg-slate-950/90 border border-white/10 rounded-xl my-3 overflow-hidden shadow-xl font-mono text-xs w-full max-w-full">
                              <div className="flex justify-between items-center px-4 py-2 bg-slate-900 border-b border-white/5 select-none">
                                <span className="text-[10px] font-semibold text-primary uppercase tracking-wider">{part.language}</span>
                                <div className="flex items-center gap-2">
                                  <button
                                    onClick={() => {
                                      navigator.clipboard.writeText(part.code);
                                      setCopiedBlockIdx(blockKey);
                                      setTimeout(() => setCopiedBlockIdx(null), 2000);
                                    }}
                                    className="p-1 rounded text-muted-foreground hover:text-white hover:bg-white/5 transition-colors cursor-pointer"
                                    title="Copy Code"
                                  >
                                    {isCopied ? <Check className="w-3.5 h-3.5 text-green-400" /> : <Copy className="w-3.5 h-3.5" />}
                                  </button>
                                  <button
                                    onClick={() => {
                                      const blob = new Blob([part.code], { type: 'text/plain' });
                                      const url = URL.createObjectURL(blob);
                                      const a = document.createElement('a');
                                      a.href = url;
                                      
                                      let fname = part.filename;
                                      if (!fname) {
                                        const ext = part.language === 'python' ? 'py' : part.language === 'javascript' ? 'js' : part.language === 'typescript' ? 'ts' : part.language === 'html' ? 'html' : part.language === 'css' ? 'css' : part.language === 'json' ? 'json' : part.language === 'yaml' ? 'yml' : part.language === 'md' ? 'md' : 'txt';
                                        fname = `code_${idx}_${pIdx}.${ext}`;
                                      } else {
                                        // Just get the basename for single file download
                                        fname = fname.split('/').pop() || fname;
                                      }
                                      
                                      a.download = fname;
                                      a.click();
                                      URL.revokeObjectURL(url);
                                    }}
                                    className="p-1 rounded text-muted-foreground hover:text-white hover:bg-white/5 transition-colors cursor-pointer"
                                    title="Download File"
                                  >
                                    <Download className="w-3.5 h-3.5" />
                                  </button>
                                </div>
                              </div>
                              <div className="p-4 overflow-x-auto text-[#e2e8f0] select-text whitespace-pre leading-relaxed">{part.code}</div>
                            </div>
                          );
                        })}
                      </div>

                      {/* Saved files list */}
                      {msg.saved_files && msg.saved_files.length > 0 && (
                        <div className="mt-3 flex flex-wrap gap-2 pt-3 border-t border-white/5">
                          {msg.saved_files.map((file, fIdx) => (
                            <div key={`${file}-${fIdx}`} className="flex items-center gap-1.5 bg-green-500/10 border border-green-500/20 text-green-400 px-2 py-1 rounded-md text-xs font-mono">
                              <FileCode className="w-3 h-3" />
                              <span>{file}</span>
                              <span className="opacity-60">(Saved)</span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}
            {pendingInput && (
              <div className="bg-slate-950/80 border border-primary/30 backdrop-blur-md rounded-2xl p-5 space-y-4 shadow-[0_0_25px_rgba(80,37,208,0.2)] animate-in fade-in slide-in-from-bottom-3 duration-300 max-w-[90%] mx-auto my-6">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="relative flex h-2 w-2">
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-amber-400 opacity-75"></span>
                      <span className="relative inline-flex rounded-full h-2 w-2 bg-amber-500"></span>
                    </span>
                    <span className="text-xs font-bold uppercase tracking-wider text-amber-400">
                      Steering Gateway Intercepted
                    </span>
                  </div>
                  <span className="text-[10px] text-muted-foreground bg-white/5 px-2 py-0.5 rounded">
                    Human-in-the-Loop Active
                  </span>
                </div>
                
                <div className="space-y-1">
                  <h4 className="text-xs font-semibold text-white/90">
                    Reviewing Output from: <span className="text-primary font-bold">{pendingInput.agent_name}</span>
                  </h4>
                  <p className="text-[11px] text-muted-foreground leading-relaxed">
                    You can approve their work to move to the next phase, steer them by typing corrections/modifications below, or terminate the execution.
                  </p>
                </div>

                <div className="space-y-1.5">
                  <label className="text-[10px] uppercase font-bold tracking-wider text-white/50">Steering Guidance (Optional)</label>
                  <textarea
                    value={feedbackText}
                    onChange={(e) => setFeedbackText(e.target.value)}
                    placeholder="Type feedback here (e.g. 'Rename function X to Y', 'Add error handling for connection timeouts')..."
                    rows={3}
                    className="w-full bg-black/50 border border-white/10 rounded-xl p-3 text-xs text-white focus:outline-none focus:ring-1 focus:ring-primary resize-none leading-relaxed"
                  />
                </div>

                <div className="flex flex-wrap gap-3.5 pt-1">
                  <button
                    onClick={() => handleSteerResponse('steer')}
                    disabled={!feedbackText.trim()}
                    className="flex-1 min-w-[120px] bg-primary hover:bg-primary/90 text-white font-semibold text-xs py-2.5 px-4 rounded-xl shadow-lg transition-all flex items-center justify-center gap-1.5 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    Submit Guidance
                  </button>
                  <button
                    onClick={() => handleSteerResponse('approve')}
                    className="flex-1 min-w-[120px] bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs py-2.5 px-4 rounded-xl shadow-lg transition-all flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    <Check className="w-3.5 h-3.5 stroke-[3]" />
                    Approve & Continue
                  </button>
                  <button
                    onClick={() => handleSteerResponse('abort')}
                    className="flex-1 min-w-[120px] border border-red-500/30 hover:border-red-500 bg-red-950/20 text-red-400 hover:text-white font-semibold text-xs py-2.5 px-4 rounded-xl transition-all flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    <X className="w-3.5 h-3.5" />
                    Abort Swarm
                  </button>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Console / Workspace events sidebar */}
          <div className="w-80 border-l border-white/10 bg-[#0a0a10] flex flex-col h-full overflow-hidden select-none">
            <div className="p-4 border-b border-white/5 flex items-center gap-2 bg-white/[0.01]">
              <Terminal className="w-4 h-4 text-primary" />
              <h4 className="text-xs font-bold uppercase tracking-wider">Workspace Terminal</h4>
            </div>
            <div className="flex-1 overflow-y-auto p-4 font-mono text-[10px] space-y-2.5 text-muted-foreground leading-relaxed">
              {terminalLogs.length === 0 ? (
                <div className="text-center py-8 text-white/20 italic">No output logs yet.</div>
              ) : (
                terminalLogs.map((log, idx) => {
                  let logColor = "text-muted-foreground";
                  if (log.startsWith("[Workspace]")) logColor = "text-green-400 font-semibold";
                  else if (log.startsWith("[Error]")) logColor = "text-red-400 font-bold";
                  else if (log.startsWith("[System]")) logColor = "text-blue-400 font-medium";

                  return (
                    <div key={idx} className={`${logColor} break-all`}>
                      <span className="text-white/20 mr-1.5">&gt;</span>
                      {log}
                    </div>
                  );
                })
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
