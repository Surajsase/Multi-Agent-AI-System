import React, { useState, useEffect } from 'react';
import { Network, Search, PenTool, Code2, LineChart, Layers, Bot, Globe, GitBranch, Database, Plus } from 'lucide-react';
import { useAuthStore } from '@/lib/store/auth';
import { AgentDialog } from '@/app/agents/components/AgentDialog';

const agentTypes = [
  { type: 'orchestrator', label: 'Orchestrator', icon: Network, color: 'border-primary text-primary' },
  { type: 'product_manager', label: 'Product Manager', icon: Layers, color: 'border-indigo-500 text-indigo-500' },
  { type: 'research', label: 'Research Agent', icon: Search, color: 'border-blue-500 text-blue-500' },
  { type: 'ui_ux_designer', label: 'UI/UX Designer', icon: PenTool, color: 'border-pink-500 text-pink-500' },
  { type: 'software_architect', label: 'Software Architect', icon: Network, color: 'border-purple-500 text-purple-500' },
  { type: 'frontend_developer', label: 'Frontend Dev', icon: Code2, color: 'border-cyan-500 text-cyan-500' },
  { type: 'backend_developer', label: 'Backend Dev', icon: Code2, color: 'border-green-500 text-green-500' },
  { type: 'database_architect', label: 'Database Architect', icon: Layers, color: 'border-orange-500 text-orange-500' },
  { type: 'qa', label: 'QA Agent', icon: Search, color: 'border-red-500 text-red-500' },
  { type: 'security', label: 'Security Agent', icon: Network, color: 'border-red-600 text-red-600' },
  { type: 'github', label: 'GitHub Agent', icon: Code2, color: 'border-gray-400 text-gray-400' },
  { type: 'devops', label: 'DevOps Agent', icon: Layers, color: 'border-blue-600 text-blue-600' },
  { type: 'deploy', label: 'Deployment Agent', icon: Network, color: 'border-emerald-500 text-emerald-500' },
  { type: 'monitoring', label: 'Monitoring Agent', icon: LineChart, color: 'border-teal-500 text-teal-500' },
  { type: 'marketing', label: 'Marketing Agent', icon: PenTool, color: 'border-yellow-500 text-yellow-500' },
  { type: 'sales', label: 'Sales Agent', icon: LineChart, color: 'border-green-400 text-green-400' },
  { type: 'critic', label: 'Critic Agent', icon: Search, color: 'border-rose-500 text-rose-500' },
  { type: 'reflection', label: 'Reflection Agent', icon: Layers, color: 'border-purple-400 text-purple-400' },
  { type: 'writer', label: 'Writer Agent', icon: PenTool, color: 'border-green-500 text-green-500' },
  { type: 'coder', label: 'Coder Agent', icon: Code2, color: 'border-purple-500 text-purple-500' },
  { type: 'analyst', label: 'Analyst Agent', icon: LineChart, color: 'border-orange-500 text-orange-500' },
  { type: 'aggregator', label: 'Aggregator', icon: Layers, color: 'border-pink-500 text-pink-500' },
  { type: 'agent', label: 'Blank Agent', icon: Bot, color: 'border-white text-white font-bold bg-white/10' }
];

const actionTypes = [
  { type: 'webhook', label: 'Webhook Trigger', icon: Globe, color: 'border-yellow-400 text-yellow-400' },
  { type: 'api', label: 'API Request', icon: Code2, color: 'border-cyan-400 text-cyan-400' },
  { type: 'logic', label: 'Logic (If/Else)', icon: GitBranch, color: 'border-orange-500 text-orange-500' },
  { type: 'database', label: 'Database Action', icon: Database, color: 'border-emerald-500 text-emerald-500' }
];

interface SidebarProps {
  projectId: string | null;
  refreshKey?: number;
}

export default function Sidebar({ projectId, refreshKey }: SidebarProps) {
  const { token } = useAuthStore();
  const [customAgents, setCustomAgents] = useState<any[]>([]);
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  const fetchCustomAgents = () => {
    if (!projectId) return;

    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }

    if (activeToken) {
      fetch(`http://localhost:8000/api/v1/agents/project/${projectId}`, {
        headers: { Authorization: `Bearer ${activeToken}` }
      })
      .then(res => res.json())
      .then(data => {
        if (Array.isArray(data)) setCustomAgents(data);
      })
      .catch(console.error);
    }
  };

  useEffect(() => {
    fetchCustomAgents();
  }, [projectId, token, refreshKey]);

  const handleSaveCustomAgent = async (payload: any) => {
    if (!projectId) return;
    setIsSaving(true);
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
        setCreateModalOpen(false);
        fetchCustomAgents();
      } else {
        console.error("Failed to create agent:", await res.text());
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsSaving(false);
    }
  };
  const onDragStart = (event: React.DragEvent<HTMLDivElement>, nodeType: string, label: string, customData?: any) => {
    event.dataTransfer.setData('application/reactflow', nodeType);
    event.dataTransfer.setData('application/label', label);
    if (customData) {
      event.dataTransfer.setData('application/customData', JSON.stringify(customData));
    }
    event.dataTransfer.effectAllowed = 'move';
  };

  return (
    <aside className="w-64 border-r border-white/10 bg-card p-4 flex flex-col gap-4 overflow-y-auto">
      <div>
        <h3 className="text-lg font-semibold text-white mb-1">Canvas Nodes</h3>
        <p className="text-xs text-muted-foreground mb-4">Drag and drop nodes onto the canvas.</p>
      </div>

      <div className="flex flex-col gap-3">
        <div className="mb-1">
          <h3 className="text-sm font-semibold text-white/70 uppercase tracking-wider">Triggers & Actions</h3>
        </div>
        {actionTypes.map((action) => (
          <div
            key={action.type}
            className={`flex items-center gap-3 p-3 rounded-lg border border-white/10 bg-white/5 cursor-grab hover:bg-white/10 transition-colors hover:border-white/20`}
            onDragStart={(event) => onDragStart(event, action.type, action.label)}
            draggable
          >
            <div className={`p-2 rounded-md border ${action.color} bg-white/5`}>
              <action.icon className="w-4 h-4" />
            </div>
            <span className="text-sm font-medium text-white">{action.label}</span>
          </div>
        ))}

        <div className="mt-4 mb-1">
          <h3 className="text-sm font-semibold text-white/70 uppercase tracking-wider">System Agents</h3>
        </div>
        {agentTypes.map((agent) => (
          <div
            key={agent.type}
            className={`flex items-center gap-3 p-3 rounded-lg border border-white/10 bg-white/5 cursor-grab hover:bg-white/10 transition-colors hover:border-white/20`}
            onDragStart={(event) => onDragStart(event, agent.type, agent.label)}
            draggable
          >
            <div className={`p-2 rounded-md border ${agent.color} bg-white/5`}>
              <agent.icon className="w-4 h-4" />
            </div>
            <span className="text-sm font-medium text-white">{agent.label}</span>
          </div>
        ))}

        <div className="mt-4 mb-2 flex justify-between items-center border-t border-white/5 pt-4">
          <h3 className="text-sm font-semibold text-white/70 uppercase tracking-wider">Custom Agents</h3>
          {projectId && (
            <button
              onClick={() => setCreateModalOpen(true)}
              className="p-1 rounded hover:bg-white/5 text-muted-foreground hover:text-white transition-colors cursor-pointer"
              title="Create Custom Agent"
            >
              <Plus className="w-4 h-4" />
            </button>
          )}
        </div>
        {customAgents.length === 0 ? (
          <p className="text-xs text-muted-foreground/50 italic px-1 py-2">No custom agents. Click + to add one.</p>
        ) : (
          customAgents.map((agent) => (
            <div
              key={agent.id}
              className="flex items-center gap-3 p-3 rounded-lg border border-primary/20 bg-primary/5 cursor-grab hover:bg-primary/10 transition-colors hover:border-primary/40"
              onDragStart={(event) => onDragStart(event, 'custom_agent', agent.name, {
                systemPrompt: agent.system_prompt,
                tools: Array.isArray(agent.capabilities) ? agent.capabilities.join(", ") : agent.capabilities,
                model_name: agent.model_name
              })}
              draggable
            >
              <div className="p-2 rounded-md border border-primary text-primary bg-primary/10">
                <Bot className="w-4 h-4" />
              </div>
              <div className="flex flex-col">
                <span className="text-sm font-medium text-white">{agent.name}</span>
                <span className="text-xs text-muted-foreground truncate w-32">{agent.model_name}</span>
              </div>
            </div>
          ))
        )}

        <AgentDialog
          open={createModalOpen}
          onOpenChange={setCreateModalOpen}
          onSave={handleSaveCustomAgent}
          isLoading={isSaving}
        />
      </div>
    </aside>
  );
}
