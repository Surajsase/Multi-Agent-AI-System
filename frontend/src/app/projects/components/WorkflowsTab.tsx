import React, { useState, useEffect } from 'react';
import { Layers, PlayCircle, Loader2, Plus, ArrowRight } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useRouter } from 'next/navigation';

interface Workflow {
  id: string;
  name: string;
  description: string;
  created_at: string;
}

export function WorkflowsTab({ projectId, token }: { projectId: string; token: string }) {
  const [workflows, setWorkflows] = useState<Workflow[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const fetchWorkflows = async () => {
      try {
        const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/workflows`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok) setWorkflows(await res.json());
      } catch (e) {
        console.error(e);
      } finally {
        setIsLoading(false);
      }
    };
    fetchWorkflows();
  }, [projectId]);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-xl font-medium text-white flex items-center">
          <Layers className="w-5 h-5 mr-2 text-primary" />
          Assigned Workflows & Agents
        </h3>
        <Button onClick={() => router.push(`/workflows?projectId=${projectId}`)} className="bg-primary hover:bg-primary/80 text-white">
          <Plus className="w-4 h-4 mr-2" />
          Create Workflow
        </Button>
      </div>

      {isLoading ? (
        <div className="flex justify-center p-8"><Loader2 className="w-6 h-6 animate-spin text-primary" /></div>
      ) : workflows.length === 0 ? (
        <div className="p-12 text-center text-muted-foreground border border-white/5 rounded-xl bg-white/5 border-dashed">
          <Layers className="w-12 h-12 mx-auto text-white/10 mb-4" />
          <h4 className="text-lg text-white mb-2">No Workflows Assigned</h4>
          <p className="max-w-md mx-auto mb-6">Create a new DAG workflow and assign it to this project to start automating tasks.</p>
          <Button onClick={() => router.push(`/workflows?projectId=${projectId}`)} variant="outline" className="border-white/10">Go to Workflow Builder</Button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {workflows.map(wf => (
            <div key={wf.id} className="p-6 rounded-xl border border-white/10 bg-black/40 hover:bg-white/5 transition-all group">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h4 className="font-bold text-white text-lg">{wf.name}</h4>
                  {wf.description && <p className="text-sm text-muted-foreground mt-1 line-clamp-2">{wf.description}</p>}
                </div>
                <div className="w-10 h-10 rounded-full bg-primary/20 flex items-center justify-center">
                  <Layers className="w-5 h-5 text-primary" />
                </div>
              </div>
              <div className="flex items-center justify-between mt-6 pt-4 border-t border-white/5">
                <span className="text-xs text-muted-foreground">Added {new Date(wf.created_at).toLocaleDateString()}</span>
                <Button onClick={() => router.push(`/workflows?projectId=${projectId}&workflowId=${wf.id}`)} variant="ghost" className="text-primary hover:bg-primary/20 hover:text-primary">
                  <PlayCircle className="w-4 h-4 mr-2" />
                  Open Builder <ArrowRight className="w-4 h-4 ml-1" />
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
