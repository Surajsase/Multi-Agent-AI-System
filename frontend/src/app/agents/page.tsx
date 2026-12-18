"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Bot, Code, Edit2, LayoutGrid, List, Plus, Search, Trash2, BrainCircuit } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { AgentDialog } from "./components/AgentDialog";
import { useAuthStore } from "@/lib/store/auth";

export default function AgentsPage() {
  const [agents, setAgents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editingAgent, setEditingAgent] = useState<any>(null);
  const { token, user, logout } = useAuthStore();
  const router = useRouter();
  
  // Hardcoded project ID for the demo, normally fetched from active context
  const projectId = "00000000-0000-0000-0000-000000000000";

  const fetchAgents = async () => {
    try {
      // First try to fetch the default project id, or if we had a project dropdown, use that.
      // For now we'll just query all agents for a mock project, or if we had an endpoint that lists all agents for current user.
      // Since our endpoint is /agents/project/{project_id}, we need a valid project ID.
      // First try to fetch the default project id
      const projRes = await fetch("/api/v1/projects/", {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (projRes.status === 401) {
        logout();
        router.push("/login");
        return;
      }
      if (!projRes.ok) throw new Error("Failed to fetch projects");
      let projects = await projRes.json();
      
      let activeProjectId;
      if (projects.length === 0) {
        // Create a default project automatically
        const createProjRes = await fetch("/api/v1/projects/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`
          },
          body: JSON.stringify({ name: "Default Project", description: "Auto-generated default project" })
        });
        if (!createProjRes.ok) throw new Error("Failed to create default project");
        const newProject = await createProjRes.json();
        activeProjectId = newProject.id;
      } else {
        activeProjectId = projects[0].id;
      }
      
      const res = await fetch(`/api/v1/agents/project/${activeProjectId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setAgents(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (token) {
      fetchAgents();
    }
  }, [token]);

  const handleSave = async (payload: any) => {
    try {
      let res;
      if (editingAgent) {
        res = await fetch(`/api/v1/agents/${editingAgent.id}`, {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(payload),
        });
      } else {
        // Need to get project id
        const projRes = await fetch("/api/v1/projects/", {
          headers: { Authorization: `Bearer ${token}` }
        });
        const projects = await projRes.json();
        if (projects.length > 0) {
           payload.project_id = projects[0].id;
        } else {
           // Create a default project automatically
           const createProjRes = await fetch("/api/v1/projects/", {
             method: "POST",
             headers: {
               "Content-Type": "application/json",
               Authorization: `Bearer ${token}`
             },
             body: JSON.stringify({ name: "Default Project", description: "Auto-generated default project" })
           });
           if (!createProjRes.ok) throw new Error("Failed to create default project");
           const newProject = await createProjRes.json();
           payload.project_id = newProject.id;
        }

        res = await fetch("/api/v1/agents/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(payload),
        });
      }

      if (res?.ok) {
        setDialogOpen(false);
        fetchAgents();
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this agent?")) return;
    try {
      const res = await fetch(`/api/v1/agents/${id}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        fetchAgents();
      }
    } catch (err) {
      console.error(err);
    }
  };

  const openCreate = () => {
    setEditingAgent(null);
    setDialogOpen(true);
  };

  const openEdit = (agent: any) => {
    setEditingAgent(agent);
    setDialogOpen(true);
  };

  const filteredAgents = agents.filter(a => 
    a.name.toLowerCase().includes(search.toLowerCase()) || 
    (a.description && a.description.toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <div className="p-8 h-full flex flex-col">
      <header className="flex justify-between items-start mb-8">
        <div>
          <h2 className="text-3xl font-bold flex items-center space-x-2">
            <Bot className="text-primary w-8 h-8" />
            <span>Agent Management</span>
          </h2>
          <p className="text-muted-foreground mt-1">Deploy, configure, and monitor your autonomous AI agents.</p>
        </div>
        <Button onClick={openCreate} className="bg-primary hover:bg-primary/80 text-white">
          <Plus className="w-4 h-4 mr-2" />
          Create Agent
        </Button>
      </header>

      <Tabs defaultValue="card" className="flex-1 flex flex-col">
        <div className="flex items-center justify-between mb-6">
          <div className="relative w-72">
            <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
            <Input 
              placeholder="Search agents..." 
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9 bg-black/40 border-white/10"
            />
          </div>
          <TabsList className="bg-black/40 border border-white/10">
            <TabsTrigger value="card" className="data-[state=active]:bg-white/10"><LayoutGrid className="w-4 h-4 mr-2" /> Card</TabsTrigger>
            <TabsTrigger value="table" className="data-[state=active]:bg-white/10"><List className="w-4 h-4 mr-2" /> Table</TabsTrigger>
          </TabsList>
        </div>

        {loading ? (
          <div className="flex-1 flex items-center justify-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
          </div>
        ) : filteredAgents.length === 0 ? (
          <div className="flex-1 flex flex-col items-center justify-center text-center p-8 border border-dashed border-white/10 rounded-xl bg-white/5">
            <Bot className="w-12 h-12 text-muted-foreground mb-4" />
            <h3 className="text-xl font-semibold mb-2">No agents found</h3>
            <p className="text-muted-foreground max-w-sm mb-6">You haven't created any agents yet, or none match your search criteria.</p>
            <Button onClick={openCreate} variant="outline" className="border-primary/50 text-primary hover:bg-primary/10">
              <Plus className="w-4 h-4 mr-2" /> Create your first agent
            </Button>
          </div>
        ) : (
          <>
            <TabsContent value="card" className="flex-1 m-0">
              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
                {filteredAgents.map((agent) => (
                  <Card key={agent.id} className="glass-panel border-white/10 hover:border-primary/30 transition-colors duration-300 group flex flex-col">
                    <CardHeader className="pb-3">
                      <div className="flex justify-between items-start">
                        <div>
                          <CardTitle className="text-xl font-bold group-hover:text-primary transition-colors">
                            {agent.name}
                          </CardTitle>
                          <div className="flex items-center gap-2 mt-2">
                            <Badge variant="outline" className="bg-black/40 border-white/10 text-xs">
                              {agent.model_name}
                            </Badge>
                            <Badge variant={agent.status === "active" ? "default" : "secondary"} className={agent.status === "active" ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/20" : ""}>
                              {agent.status}
                            </Badge>
                          </div>
                        </div>
                        <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                          <Button size="icon-sm" variant="ghost" onClick={() => openEdit(agent)}>
                            <Edit2 className="w-4 h-4 text-blue-400" />
                          </Button>
                          <Button size="icon-sm" variant="ghost" onClick={() => handleDelete(agent.id)}>
                            <Trash2 className="w-4 h-4 text-destructive" />
                          </Button>
                        </div>
                      </div>
                    </CardHeader>
                    <CardContent className="flex-1 pb-4">
                      <p className="text-sm text-muted-foreground line-clamp-2 mb-4">
                        {agent.description || "No description provided."}
                      </p>
                      <div className="space-y-3">
                        <div className="flex items-center gap-2 text-xs text-white/70">
                          <BrainCircuit className={`w-4 h-4 ${agent.memory_enabled ? "text-purple-400" : "text-muted-foreground"}`} />
                          <span>Memory: {agent.memory_enabled ? "Enabled" : "Disabled"}</span>
                        </div>
                        <div className="flex flex-wrap gap-1">
                          {agent.capabilities?.slice(0, 3).map((cap: string) => (
                            <span key={cap} className="px-2 py-1 bg-white/5 border border-white/10 rounded-md text-[10px] font-mono text-primary/80">
                              {cap}
                            </span>
                          ))}
                          {agent.capabilities?.length > 3 && (
                            <span className="px-2 py-1 bg-white/5 border border-white/10 rounded-md text-[10px] text-muted-foreground">
                              +{agent.capabilities.length - 3} more
                            </span>
                          )}
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </TabsContent>

            <TabsContent value="table" className="flex-1 m-0 bg-black/20 border border-white/10 rounded-xl overflow-hidden">
              <Table>
                <TableHeader className="bg-black/40">
                  <TableRow className="border-white/10 hover:bg-transparent">
                    <TableHead>Agent Name</TableHead>
                    <TableHead>Model</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Memory</TableHead>
                    <TableHead>Tools</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredAgents.map((agent) => (
                    <TableRow key={agent.id} className="border-white/10 hover:bg-white/5">
                      <TableCell className="font-medium">
                        <div>{agent.name}</div>
                        <div className="text-xs text-muted-foreground truncate max-w-[200px]">{agent.description}</div>
                      </TableCell>
                      <TableCell><Badge variant="outline" className="border-white/10">{agent.model_name}</Badge></TableCell>
                      <TableCell>
                        <Badge variant={agent.status === "active" ? "default" : "secondary"} className={agent.status === "active" ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/20" : ""}>
                          {agent.status}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        {agent.memory_enabled ? (
                          <span className="text-purple-400 text-xs font-medium bg-purple-400/10 px-2 py-1 rounded">Enabled</span>
                        ) : (
                          <span className="text-muted-foreground text-xs bg-white/5 px-2 py-1 rounded">Disabled</span>
                        )}
                      </TableCell>
                      <TableCell>
                        <div className="flex gap-1">
                          {agent.capabilities?.length || 0} tools
                        </div>
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex justify-end gap-2">
                          <Button size="sm" variant="ghost" onClick={() => openEdit(agent)} className="h-8 px-2 text-blue-400 hover:text-blue-300 hover:bg-blue-400/10">
                            Edit
                          </Button>
                          <Button size="sm" variant="ghost" onClick={() => handleDelete(agent.id)} className="h-8 px-2 text-destructive hover:text-destructive hover:bg-destructive/10">
                            Delete
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TabsContent>
          </>
        )}
      </Tabs>

      <AgentDialog 
        open={dialogOpen} 
        onOpenChange={setDialogOpen} 
        onSave={handleSave} 
        editingAgent={editingAgent} 
      />
    </div>
  );
}
