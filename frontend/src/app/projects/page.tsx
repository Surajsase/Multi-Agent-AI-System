"use client";

import { useEffect, useState } from "react";
import { FolderGit2, Plus, ArrowRight, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAuthStore } from "@/lib/store/auth";
import { useRouter } from "next/navigation";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { CreateProjectModal } from "./components/CreateProjectModal";

import { apiFetch } from "@/lib/api-client";

interface Project {
  id: string;
  name: string;
  description: string;
  created_at: string;
}

export default function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { token, logout } = useAuthStore();
  const router = useRouter();

  const fetchProjects = async () => {
    if (!token) {
      router.push("/login");
      return;
    }
    setIsLoading(true);
    try {
      const data = await apiFetch<Project[]>("/api/v1/projects");
      setProjects(data);
    } catch (err: any) {
      console.error(err);
      if (err.message.includes("401") || err.message.includes("Unauthorized")) {
        logout();
        router.push("/login");
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchProjects();
  }, [token]);

  return (
    <div className="p-8 max-w-7xl mx-auto">
      <header className="flex justify-between items-center mb-8">
        <div>
          <h2 className="text-3xl font-bold flex items-center space-x-2">
            <FolderGit2 className="text-primary w-8 h-8" />
            <span>Project Workspaces</span>
          </h2>
          <p className="text-muted-foreground mt-1">Manage isolated workspaces, files, and multi-agent workflows.</p>
        </div>
        <Button onClick={() => setIsModalOpen(true)} className="bg-primary hover:bg-primary/80 text-white shadow-[0_0_20px_rgba(80,37,208,0.3)]">
          <Plus className="w-4 h-4 mr-2" />
          New Workspace
        </Button>
      </header>

      <div className="glass-panel border-white/10 rounded-xl overflow-hidden shadow-2xl relative">
        {isLoading ? (
          <div className="h-64 flex flex-col items-center justify-center">
            <Loader2 className="w-8 h-8 animate-spin text-primary mb-4" />
            <p className="text-muted-foreground font-medium tracking-wider animate-pulse">LOADING WORKSPACES...</p>
          </div>
        ) : projects.length === 0 ? (
          <div className="h-64 flex flex-col items-center justify-center text-center px-4">
            <FolderGit2 className="w-12 h-12 text-white/10 mb-4" />
            <h3 className="text-xl font-medium text-white mb-2">No Workspaces Found</h3>
            <p className="text-muted-foreground mb-6 max-w-md">Create your first isolated project workspace to start assigning AI agents to your workflows.</p>
            <Button onClick={() => setIsModalOpen(true)} variant="outline" className="border-white/10 hover:bg-white/5">
              Create First Workspace
            </Button>
          </div>
        ) : (
          <Table>
            <TableHeader className="bg-black/40 border-b border-white/10">
              <TableRow className="hover:bg-transparent">
                <TableHead className="text-muted-foreground font-medium w-[150px]">ID</TableHead>
                <TableHead className="text-muted-foreground font-medium">Workspace Name</TableHead>
                <TableHead className="text-muted-foreground font-medium text-right">Created</TableHead>
                <TableHead className="w-[100px]"></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {projects.map((project) => (
                <TableRow 
                  key={project.id} 
                  className="border-b border-white/5 hover:bg-white/5 cursor-pointer transition-colors group"
                  onClick={() => router.push(`/projects/${project.id}`)}
                >
                  <TableCell className="font-mono text-xs text-muted-foreground">
                    {project.id.split('-')[0]}...
                  </TableCell>
                  <TableCell>
                    <div className="font-medium text-foreground">{project.name}</div>
                    {project.description && (
                      <div className="text-xs text-muted-foreground mt-1 truncate max-w-md">{project.description}</div>
                    )}
                  </TableCell>
                  <TableCell className="text-right text-muted-foreground">
                    {new Date(project.created_at).toLocaleDateString()}
                  </TableCell>
                  <TableCell>
                    <div className="flex justify-end opacity-0 group-hover:opacity-100 transition-opacity">
                      <Button size="sm" variant="ghost" className="h-8 w-8 p-0 hover:text-primary">
                        <ArrowRight className="h-4 w-4" />
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </div>

      <CreateProjectModal 
        isOpen={isModalOpen} 
        onClose={() => setIsModalOpen(false)} 
        onProjectCreated={fetchProjects}
        token={token || ''}
      />
    </div>
  );
}
