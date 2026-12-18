import React, { useState, useEffect } from 'react';
import { Activity, Loader2, ExternalLink } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useRouter } from 'next/navigation';

interface Execution {
  id: string;
  workflow_id: string;
  status: string;
  created_at: string;
  completed_at: string | null;
}

export function ReportsTab({ projectId, token }: { projectId: string; token: string }) {
  const [executions, setExecutions] = useState<Execution[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const fetchExecutions = async () => {
      try {
        const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/executions`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok) setExecutions(await res.json());
      } catch (e) {
        console.error(e);
      } finally {
        setIsLoading(false);
      }
    };
    fetchExecutions();
  }, [projectId]);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-xl font-medium text-white flex items-center">
          <Activity className="w-5 h-5 mr-2 text-primary" />
          Execution Reports & History
        </h3>
      </div>

      {isLoading ? (
        <div className="flex justify-center p-8"><Loader2 className="w-6 h-6 animate-spin text-primary" /></div>
      ) : executions.length === 0 ? (
        <div className="p-12 text-center text-muted-foreground border border-white/5 rounded-xl bg-white/5 border-dashed">
          <Activity className="w-12 h-12 mx-auto text-white/10 mb-4" />
          <h4 className="text-lg text-white mb-2">No Executions Found</h4>
          <p className="max-w-md mx-auto">Once you execute a workflow mapped to this project, its reports and metrics will appear here.</p>
        </div>
      ) : (
        <div className="overflow-hidden rounded-xl border border-white/10 bg-black/40">
          <table className="w-full text-left text-sm">
            <thead className="bg-white/5 text-muted-foreground">
              <tr>
                <th className="px-6 py-4 font-medium">Execution ID</th>
                <th className="px-6 py-4 font-medium">Status</th>
                <th className="px-6 py-4 font-medium">Started</th>
                <th className="px-6 py-4 font-medium">Completed</th>
                <th className="px-6 py-4 font-medium text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {executions.map((exec) => (
                <tr key={exec.id} className="hover:bg-white/5 transition-colors">
                  <td className="px-6 py-4 font-mono text-xs text-muted-foreground">{exec.id.split('-')[0]}...</td>
                  <td className="px-6 py-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      exec.status === 'COMPLETED' ? 'bg-emerald-500/10 text-emerald-400' :
                      exec.status === 'FAILED' ? 'bg-red-500/10 text-red-400' :
                      exec.status === 'RUNNING' ? 'bg-blue-500/10 text-blue-400' :
                      'bg-orange-500/10 text-orange-400'
                    }`}>
                      {exec.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-muted-foreground">{new Date(exec.created_at + (exec.created_at.endsWith('Z') ? '' : 'Z')).toLocaleString()}</td>
                  <td className="px-6 py-4 text-muted-foreground">{exec.completed_at ? new Date(exec.completed_at + (exec.completed_at.endsWith('Z') ? '' : 'Z')).toLocaleString() : '-'}</td>
                  <td className="px-6 py-4 text-right">
                    <Button onClick={() => router.push(`/workflows/monitor/${exec.id}`)} variant="ghost" size="sm" className="text-primary hover:text-primary hover:bg-primary/10">
                      View Logs <ExternalLink className="w-4 h-4 ml-2" />
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
