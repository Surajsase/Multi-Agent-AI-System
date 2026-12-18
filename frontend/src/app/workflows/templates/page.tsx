"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/store/auth";
import { Store, Download, Code, FileText, ShieldCheck, CheckCircle, Loader2, Network, Search, Trash2, Edit } from "lucide-react";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

export default function MarketplacePage() {
  const router = useRouter();
  const token = useAuthStore((state) => state.token);
  const [templates, setTemplates] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [installingId, setInstallingId] = useState<string | null>(null);
  
  const [searchQuery, setSearchQuery] = useState("");
  const [editingTemplate, setEditingTemplate] = useState<any>(null);
  const [editName, setEditName] = useState("");
  const [editDesc, setEditDesc] = useState("");
  const [isEditing, setIsEditing] = useState(false);

  useEffect(() => {
    const fetchTemplates = async () => {
      if (!token) return;
      try {
        const res = await fetch("http://localhost:8000/api/v1/workflows/templates", {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok) {
          const data = await res.json();
          setTemplates(data.templates);
        }
      } catch (err) {
        console.error("Failed to fetch templates", err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchTemplates();
  }, [token]);

  const handleUseTemplate = async (template: any) => {
    setInstallingId(template.id);
    try {
      // 1. Get user's active project (or first project)
      let pId = null;
      const projRes = await fetch("http://localhost:8000/api/v1/projects", {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (projRes.ok) {
        const projects = await projRes.json();
        if (projects.length > 0) {
          pId = projects[0].id;
        } else {
          // Create default project
          const createProj = await fetch("http://localhost:8000/api/v1/projects", {
            method: "POST",
            headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
            body: JSON.stringify({ name: "Default Project", description: "Auto-generated" })
          });
          const newProj = await createProj.json();
          pId = newProj.id;
        }
      }

      if (!pId) throw new Error("Could not find or create a project.");

      // 2. Create Workflow from template
      const wfRes = await fetch("http://localhost:8000/api/v1/workflows", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({
          name: template.name,
          description: template.description,
          definition: template.definition,
          project_id: pId
        })
      });

      if (!wfRes.ok) throw new Error("Failed to create workflow.");
      const newWf = await wfRes.json();

      // 3. Redirect to Builder
      router.push(`/workflows?workflowId=${newWf.id}`);

    } catch (err) {
      console.error(err);
      alert("Failed to install template.");
      setInstallingId(null);
    }
  };

  const handleDeleteTemplate = async (templateId: string) => {
    if (!confirm("Are you sure you want to delete this custom template?")) return;
    try {
      const res = await fetch(`http://localhost:8000/api/v1/workflows/custom-templates/${templateId}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` }
      });
      if (!res.ok) throw new Error("Failed to delete template");
      setTemplates(templates.filter(t => t.id !== templateId));
    } catch (err) {
      console.error(err);
      alert("Failed to delete template");
    }
  };

  const openEditModal = (tpl: any) => {
    setEditingTemplate(tpl);
    setEditName(tpl.name);
    setEditDesc(tpl.description || "");
  };

  const handleSaveEdit = async () => {
    if (!editingTemplate) return;
    setIsEditing(true);
    try {
      const res = await fetch(`http://localhost:8000/api/v1/workflows/custom-templates/${editingTemplate.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ name: editName, description: editDesc })
      });
      if (!res.ok) throw new Error("Failed to update template");
      
      const updated = await res.json();
      setTemplates(templates.map(t => t.id === updated.id ? updated : t));
      setEditingTemplate(null);
    } catch (err) {
      console.error(err);
      alert("Failed to update template");
    } finally {
      setIsEditing(false);
    }
  };

  const getIcon = (name: string) => {
    if (name === "Code") return <Code className="w-8 h-8 text-blue-400" />;
    if (name === "FileText") return <FileText className="w-8 h-8 text-emerald-400" />;
    if (name === "ShieldCheck") return <ShieldCheck className="w-8 h-8 text-purple-400" />;
    if (name === "User") return <Store className="w-8 h-8 text-pink-400" />;
    return <Store className="w-8 h-8 text-primary" />;
  };

  return (
    <div className="flex-1 flex flex-col bg-[#0b0b12] text-foreground h-screen overflow-y-auto">
      <div className="p-8 max-w-7xl mx-auto w-full">
        
        <div className="flex items-center space-x-4 mb-8">
          <div className="p-3 bg-primary/20 rounded-xl border border-primary/30">
            <Store className="w-8 h-8 text-primary" />
          </div>
          <div>
            <h1 className="text-3xl font-bold glow-text">Workflow Marketplace</h1>
            <p className="text-muted-foreground mt-1 text-sm">
              Discover and install one-click pre-built agent swarms for complex tasks.
            </p>
          </div>
        </div>

        <div className="mb-8 relative z-20">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-white/40" />
          <input 
            type="text" 
            placeholder="Search templates by name, description, or category..." 
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full glass-card border border-white/10 rounded-xl py-3 pl-10 pr-4 text-white placeholder:text-white/30 focus:outline-none focus:border-primary/50 focus:ring-1 focus:ring-primary/50 transition-all"
          />
        </div>

        {isLoading ? (
          <div className="flex justify-center items-center py-20">
            <Loader2 className="w-10 h-10 animate-spin text-primary" />
          </div>
        ) : (
          <div className="space-y-16">
            {Object.entries(
              templates
                .filter(tpl => {
                  const q = searchQuery.toLowerCase();
                  return tpl.name.toLowerCase().includes(q) || 
                         (tpl.description && tpl.description.toLowerCase().includes(q)) || 
                         (tpl.category && tpl.category.toLowerCase().includes(q));
                })
                .reduce((acc, tpl) => {
                  const cat = tpl.category || "Uncategorized";
                  if (!acc[cat]) acc[cat] = [];
                  acc[cat].push(tpl);
                  return acc;
                }, {} as Record<string, any[]>)
            ).map(([category, catTemplates]: [string, any]) => (
              <div key={category}>
                <h2 className="text-xl font-bold text-white mb-6 flex items-center border-b border-white/10 pb-4">
                  <span className="text-white/80">{category}</span>
                  <span className="ml-3 px-2 py-0.5 bg-white/10 text-white/50 text-xs rounded-full">
                    {catTemplates.length}
                  </span>
                </h2>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {catTemplates.map((tpl: any) => (
                    <div 
                      key={tpl.id} 
                      className="glass-card rounded-2xl p-6 flex flex-col z-20"
                    >
                      <div className="flex items-start justify-between mb-4">
                        <div className={`p-3 bg-black/40 rounded-xl border ${tpl.is_custom ? 'border-pink-500/30' : 'border-white/5'}`}>
                          {getIcon(tpl.icon)}
                        </div>
                        <div className="flex space-x-2">
                          {tpl.is_custom && (
                            <span className="px-3 py-1 bg-pink-500/20 border border-pink-500/30 rounded-full text-xs font-bold text-pink-400">
                              My Custom Template
                            </span>
                          )}
                        </div>
                      </div>
                      
                      <div className="flex items-start justify-between">
                        <h3 className="text-xl font-bold text-white/90 mb-2">{tpl.name}</h3>
                        {tpl.is_custom && (
                          <div className="flex space-x-1">
                            <button onClick={() => openEditModal(tpl)} className="p-1.5 text-white/40 hover:text-white/90 hover:bg-white/10 rounded-md transition-colors">
                              <Edit className="w-4 h-4" />
                            </button>
                            <button onClick={() => handleDeleteTemplate(tpl.id)} className="p-1.5 text-white/40 hover:text-red-400 hover:bg-red-400/10 rounded-md transition-colors">
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        )}
                      </div>
                      <p className="text-sm text-muted-foreground flex-1 mb-6 leading-relaxed">
                        {tpl.description}
                      </p>
      
                      <div className="flex items-center justify-between border-t border-white/10 pt-4 mt-auto">
                        <div className="text-xs font-mono text-white/50 flex items-center">
                          <Network className="w-3.5 h-3.5 mr-1.5" />
                          {tpl.definition.nodes.length} Agents
                        </div>
                        
                        <button
                          onClick={() => handleUseTemplate(tpl)}
                          disabled={installingId !== null}
                          className="flex items-center space-x-2 px-4 py-2 bg-primary/90 hover:bg-primary text-primary-foreground font-semibold rounded-lg shadow-lg shadow-primary/20 transition-all disabled:opacity-50"
                        >
                          {installingId === tpl.id ? (
                            <>
                              <Loader2 className="w-4 h-4 animate-spin" />
                              <span>Installing...</span>
                            </>
                          ) : (
                            <>
                              <Download className="w-4 h-4" />
                              <span>Use Template</span>
                            </>
                          )}
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <Dialog open={!!editingTemplate} onOpenChange={(open) => !open && setEditingTemplate(null)}>
        <DialogContent className="sm:max-w-[425px] glass-card border border-white/10 text-white z-50">
          <DialogHeader>
            <DialogTitle>Edit Custom Template</DialogTitle>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="space-y-2">
              <Label>Template Name</Label>
              <Input 
                value={editName} 
                onChange={(e) => setEditName(e.target.value)} 
                className="bg-black/50 border-white/10"
              />
            </div>
            <div className="space-y-2">
              <Label>Description</Label>
              <Textarea 
                value={editDesc} 
                onChange={(e) => setEditDesc(e.target.value)} 
                className="bg-black/50 border-white/10 min-h-[100px]"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setEditingTemplate(null)}>Cancel</Button>
            <Button onClick={handleSaveEdit} disabled={isEditing || !editName.trim()}>
              {isEditing && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
              Save Changes
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
