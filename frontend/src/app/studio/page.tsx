"use client";

import React, { useState, useEffect } from 'react';
import { Bot, Plus, Save, Settings, Brain, Wrench, FileCode2, ChevronRight, Loader2, AlertTriangle } from 'lucide-react';
import { useAuthStore } from '@/lib/store/auth';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import PromptEditor from './components/PromptEditor';
import ToolConfigurator from './components/ToolConfigurator';
import MemoryConfigurator from './components/MemoryConfigurator';

interface Agent {
  id?: string;
  name: string;
  description: string;
  model_name: string;
  system_prompt: string;
  capabilities: any;
  memory_enabled: boolean;
  project_id: string;
}

export default function AIStudio() {
  const { token } = useAuthStore();
  const [projectId, setProjectId] = useState<string | null>(null);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'prompt' | 'tools' | 'memory'>('prompt');
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }
    if (!activeToken) {
      setError("Not authenticated");
      setIsLoading(false);
      return;
    }

    const initData = async () => {
      try {
        // Fetch projects
        const projRes = await fetch("http://localhost:8000/api/v1/projects", {
          headers: { Authorization: `Bearer ${activeToken}` }
        });
        if (!projRes.ok) throw new Error("Failed to fetch projects");
        const projects = await projRes.json();
        
        let pId = projects.length > 0 ? projects[0].id : null;
        
        // If no project exists, auto-create one
        if (!pId) {
          const createProj = await fetch("http://localhost:8000/api/v1/projects", {
            method: "POST",
            headers: { "Content-Type": "application/json", Authorization: `Bearer ${activeToken}` },
            body: JSON.stringify({ name: "Studio Project", description: "Auto-generated for Studio" })
          });
          if (createProj.ok) {
            const newProj = await createProj.json();
            pId = newProj.id;
          }
        }
        
        setProjectId(pId);

        // Fetch agents
        if (pId) {
          const agentRes = await fetch(`http://localhost:8000/api/v1/agents/project/${pId}`, {
            headers: { Authorization: `Bearer ${activeToken}` }
          });
          if (agentRes.ok) {
            const fetchedAgents = await agentRes.json();
            setAgents(fetchedAgents);
            if (fetchedAgents.length > 0) {
              setSelectedAgent(fetchedAgents[0]);
            }
          }
        }
      } catch (e: any) {
        setError(e.message);
      } finally {
        setIsLoading(false);
      }
    };
    initData();
  }, [token]);

  const handleCreateNew = () => {
    if (!projectId) return;
    const newAgent: Agent = {
      name: "New Agent",
      description: "Describe the agent's purpose...",
      model_name: "llama-3.3-70b-versatile",
      system_prompt: "You are a helpful AI assistant.",
      capabilities: ["web_search"],
      memory_enabled: false,
      project_id: projectId
    };
    setSelectedAgent(newAgent);
    setActiveTab('prompt');
  };

  const handleSave = async () => {
    if (!selectedAgent || !projectId) return;
    setIsSaving(true);
    try {
      let activeToken = token;
      if (!activeToken) {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      }

      const isUpdate = !!selectedAgent.id;
      const url = isUpdate 
        ? `http://localhost:8000/api/v1/agents/${selectedAgent.id}`
        : `http://localhost:8000/api/v1/agents`;
      const method = isUpdate ? "PUT" : "POST";

      const res = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${activeToken}` },
        body: JSON.stringify(selectedAgent)
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to save agent");
      }

      const savedAgent = await res.json();
      setSelectedAgent(savedAgent);
      
      // Update local list
      if (isUpdate) {
        setAgents(agents.map(a => a.id === savedAgent.id ? savedAgent : a));
      } else {
        setAgents([...agents, savedAgent]);
      }
    } catch (e: any) {
      alert("Error saving: " + e.message);
    } finally {
      setIsSaving(false);
    }
  };

  if (isLoading) return <div className="flex h-screen items-center justify-center bg-[#0b0b12]"><Loader2 className="w-8 h-8 animate-spin text-primary" /></div>;

  return (
    <div className="flex h-screen bg-[#0b0b12] text-white">
      {/* Left Sidebar */}
      <aside className="w-72 border-r border-white/10 bg-card flex flex-col h-full">
        <div className="p-4 border-b border-white/10 flex items-center justify-between">
          <h2 className="font-bold flex items-center text-lg">
            <Bot className="w-5 h-5 mr-2 text-primary" />
            AI Studio
          </h2>
          <Button onClick={handleCreateNew} size="sm" variant="ghost" className="h-8 w-8 p-0 text-primary hover:bg-primary/20 hover:text-primary">
            <Plus className="w-5 h-5" />
          </Button>
        </div>
        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {agents.length === 0 ? (
            <div className="text-sm text-muted-foreground text-center p-4">No custom agents found.</div>
          ) : (
            agents.map(a => (
              <button
                key={a.id}
                onClick={() => setSelectedAgent(a)}
                className={`w-full text-left p-3 rounded-lg flex items-center justify-between transition-colors ${
                  selectedAgent?.id === a.id ? 'bg-primary/20 border border-primary/50 text-white' : 'hover:bg-white/5 border border-transparent text-muted-foreground hover:text-white'
                }`}
              >
                <div className="flex flex-col truncate">
                  <span className="font-medium text-sm truncate">{a.name}</span>
                  <span className="text-xs opacity-70 truncate">{a.model_name}</span>
                </div>
                {selectedAgent?.id === a.id && <ChevronRight className="w-4 h-4 text-primary" />}
              </button>
            ))
          )}
        </div>
      </aside>

      {/* Main Editor */}
      <main className="flex-1 flex flex-col h-full relative overflow-hidden">
        {error ? (
          <div className="p-8 text-center text-red-400"><AlertTriangle className="w-8 h-8 mx-auto mb-4" />{error}</div>
        ) : !selectedAgent ? (
          <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground">
            <Bot className="w-16 h-16 mb-4 opacity-20" />
            <p>Select an agent from the sidebar or create a new one.</p>
            <Button onClick={handleCreateNew} className="mt-4 bg-primary text-white">Create Custom Agent</Button>
          </div>
        ) : (
          <>
            {/* Header */}
            <header className="p-6 border-b border-white/10 glass-panel">
              <div className="flex justify-between items-start mb-6">
                <div className="flex-1 mr-8 space-y-4">
                  <div className="flex gap-4">
                    <div className="flex-1 space-y-1">
                      <Label className="text-muted-foreground text-xs uppercase tracking-wider">Agent Name</Label>
                      <Input 
                        value={selectedAgent.name} 
                        onChange={e => setSelectedAgent({...selectedAgent, name: e.target.value})}
                        className="bg-black/20 border-white/10 text-white font-medium text-lg h-10"
                      />
                    </div>
                    <div className="w-64 space-y-1">
                      <Label className="text-muted-foreground text-xs uppercase tracking-wider">Model</Label>
                      <select 
                        value={selectedAgent.model_name}
                        onChange={e => setSelectedAgent({...selectedAgent, model_name: e.target.value})}
                        className="flex h-10 w-full items-center justify-between rounded-md border border-white/10 bg-black/20 px-3 py-2 text-sm text-white focus:outline-none focus:ring-1 focus:ring-primary"
                      >
                        <option value="llama-3.3-70b-versatile">Llama 3.3 70B</option>
                        <option value="gpt-4o">GPT-4o</option>
                        <option value="claude-3-opus">Claude 3 Opus</option>
                        <option value="mixtral-8x7b-32768">Mixtral 8x7B</option>
                      </select>
                    </div>
                  </div>
                  <div className="space-y-1">
                    <Label className="text-muted-foreground text-xs uppercase tracking-wider">Description</Label>
                    <Input 
                      value={selectedAgent.description || ''} 
                      onChange={e => setSelectedAgent({...selectedAgent, description: e.target.value})}
                      className="bg-black/20 border-white/10 text-muted-foreground h-8"
                    />
                  </div>
                </div>
                
                <Button 
                  onClick={handleSave} 
                  disabled={isSaving}
                  className="bg-primary hover:bg-primary/80 text-white flex-shrink-0"
                >
                  {isSaving ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <Save className="w-4 h-4 mr-2" />}
                  Save Agent
                </Button>
              </div>

              {/* Tabs */}
              <div className="flex space-x-6 border-b border-white/10">
                <button 
                  onClick={() => setActiveTab('prompt')}
                  className={`pb-3 text-sm font-medium transition-colors flex items-center border-b-2 ${activeTab === 'prompt' ? 'border-primary text-primary' : 'border-transparent text-muted-foreground hover:text-white'}`}
                >
                  <FileCode2 className="w-4 h-4 mr-2" /> System Prompt
                </button>
                <button 
                  onClick={() => setActiveTab('tools')}
                  className={`pb-3 text-sm font-medium transition-colors flex items-center border-b-2 ${activeTab === 'tools' ? 'border-primary text-primary' : 'border-transparent text-muted-foreground hover:text-white'}`}
                >
                  <Wrench className="w-4 h-4 mr-2" /> Attached Tools
                </button>
                <button 
                  onClick={() => setActiveTab('memory')}
                  className={`pb-3 text-sm font-medium transition-colors flex items-center border-b-2 ${activeTab === 'memory' ? 'border-primary text-primary' : 'border-transparent text-muted-foreground hover:text-white'}`}
                >
                  <Brain className="w-4 h-4 mr-2" /> Memory Config
                </button>
              </div>
            </header>

            {/* Editor Content Area */}
            <div className="flex-1 p-6 bg-black/40 overflow-hidden">
              {activeTab === 'prompt' && (
                <PromptEditor 
                  value={selectedAgent.system_prompt} 
                  onChange={(val) => setSelectedAgent({...selectedAgent, system_prompt: val})} 
                />
              )}
              {activeTab === 'tools' && (
                <ToolConfigurator 
                  value={typeof selectedAgent.capabilities === 'string' ? selectedAgent.capabilities : JSON.stringify(selectedAgent.capabilities, null, 2)} 
                  onChange={(val) => {
                    let parsed = val;
                    try { parsed = JSON.parse(val); } catch(e) {}
                    setSelectedAgent({...selectedAgent, capabilities: parsed});
                  }} 
                />
              )}
              {activeTab === 'memory' && (
                <div className="max-w-2xl">
                  <MemoryConfigurator 
                    enabled={selectedAgent.memory_enabled} 
                    onToggle={(val) => setSelectedAgent({...selectedAgent, memory_enabled: val})} 
                  />
                </div>
              )}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
