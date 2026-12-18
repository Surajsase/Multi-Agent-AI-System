import React, { useState, useEffect } from 'react';
import { CheckSquare, Plus, Loader2, MoreVertical } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';

interface Requirement {
  id: string;
  title: string;
  description: string;
  status: string;
  created_at: string;
}

export function RequirementsTab({ projectId, token }: { projectId: string; token: string }) {
  const [requirements, setRequirements] = useState<Requirement[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isAdding, setIsAdding] = useState(false);
  const [newTitle, setNewTitle] = useState('');
  const [newDesc, setNewDesc] = useState('');

  const fetchRequirements = async () => {
    setIsLoading(true);
    try {
      const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/requirements`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) setRequirements(await res.json());
    } catch (e) {
      console.error(e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => { fetchRequirements(); }, [projectId]);

  const handleAddRequirement = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim()) return;
    
    try {
      const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/requirements`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}` 
        },
        body: JSON.stringify({ title: newTitle, description: newDesc })
      });
      if (res.ok) {
        setNewTitle('');
        setNewDesc('');
        setIsAdding(false);
        fetchRequirements();
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleStatusChange = async (reqId: string, status: string) => {
    try {
      await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/requirements/${reqId}`, {
        method: 'PUT',
        headers: { 
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}` 
        },
        body: JSON.stringify({ status })
      });
      fetchRequirements();
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-xl font-medium text-white flex items-center">
          <CheckSquare className="w-5 h-5 mr-2 text-primary" />
          Project Requirements
        </h3>
        <Button onClick={() => setIsAdding(!isAdding)} className="bg-primary hover:bg-primary/80 text-white">
          <Plus className="w-4 h-4 mr-2" />
          Add Requirement
        </Button>
      </div>

      {isAdding && (
        <div className="p-6 rounded-xl border border-white/10 bg-black/40 mb-6">
          <form onSubmit={handleAddRequirement} className="space-y-4">
            <Input 
              placeholder="Requirement Title" 
              value={newTitle} 
              onChange={e => setNewTitle(e.target.value)}
              className="bg-white/5 border-white/10"
              required
            />
            <Textarea 
              placeholder="Detailed description and acceptance criteria..." 
              value={newDesc} 
              onChange={e => setNewDesc(e.target.value)}
              className="bg-white/5 border-white/10 min-h-[100px]"
            />
            <div className="flex justify-end space-x-2">
              <Button type="button" variant="ghost" onClick={() => setIsAdding(false)}>Cancel</Button>
              <Button type="submit">Save Requirement</Button>
            </div>
          </form>
        </div>
      )}

      {isLoading ? (
        <div className="flex justify-center p-8"><Loader2 className="w-6 h-6 animate-spin text-primary" /></div>
      ) : requirements.length === 0 ? (
        <div className="p-12 text-center text-muted-foreground border border-white/5 rounded-xl bg-white/5 border-dashed">
          No requirements defined yet. Add requirements to guide your agents.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {['TODO', 'IN_PROGRESS', 'DONE'].map(colStatus => (
            <div key={colStatus} className="bg-black/20 rounded-xl border border-white/5 p-4 min-h-[500px]">
              <h4 className="text-sm font-medium text-muted-foreground mb-4 flex items-center justify-between">
                <span>{colStatus.replace('_', ' ')}</span>
                <span className="bg-white/10 px-2 py-0.5 rounded-full text-xs">
                  {requirements.filter(r => r.status === colStatus).length}
                </span>
              </h4>
              <div className="space-y-3">
                {requirements.filter(r => r.status === colStatus).map(req => (
                  <div key={req.id} className="bg-black/60 p-4 rounded-lg border border-white/10 shadow-lg hover:border-primary/50 transition-colors cursor-pointer group">
                    <h5 className="font-medium text-white text-sm mb-2">{req.title}</h5>
                    {req.description && (
                      <p className="text-xs text-muted-foreground line-clamp-3 mb-3">{req.description}</p>
                    )}
                    <div className="flex justify-between items-center mt-2 pt-2 border-t border-white/5">
                      <span className="text-[10px] text-muted-foreground">{new Date(req.created_at).toLocaleDateString()}</span>
                      <select 
                        value={req.status}
                        onChange={(e) => handleStatusChange(req.id, e.target.value)}
                        className="bg-white/5 border border-white/10 rounded text-[10px] text-muted-foreground p-1 outline-none"
                      >
                        <option value="TODO">To Do</option>
                        <option value="IN_PROGRESS">In Progress</option>
                        <option value="DONE">Done</option>
                      </select>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
