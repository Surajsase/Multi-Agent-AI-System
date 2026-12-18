import { useState, useEffect } from 'react';
import { useAuthStore } from '@/lib/store/auth';
import { Search, Edit2, Trash2, Save, X } from 'lucide-react';
import { Input } from '@/components/ui/input';

export default function ShortTermTab() {
  const { token } = useAuthStore();
  const [memories, setMemories] = useState<any[]>([]);
  const [search, setSearch] = useState('');
  const [editingKey, setEditingKey] = useState<string | null>(null);
  const [editContent, setEditContent] = useState('');

  const fetchMemories = async () => {
    try {
      const res = await fetch('/api/v1/memory/list?memory_type=short', {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setMemories(data.results || []);
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    if (token) fetchMemories();
  }, [token]);

  const handleDelete = async (key: string) => {
    if (!confirm('Are you sure you want to delete this memory?')) return;
    try {
      await fetch(`/api/v1/memory/delete?key=${encodeURIComponent(key)}&memory_type=short`, {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${token}` }
      });
      fetchMemories();
    } catch (e) {
      console.error(e);
    }
  };

  const handleSaveEdit = async (key: string) => {
    try {
      const parsedData = JSON.parse(editContent);
      await fetch(`/api/v1/memory/update?key=${encodeURIComponent(key)}&memory_type=short`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify(parsedData)
      });
      setEditingKey(null);
      fetchMemories();
    } catch (e) {
      alert("Invalid JSON content");
    }
  };

  const filtered = memories.filter(m => m.id.toLowerCase().includes(search.toLowerCase()));

  return (
    <div className="flex flex-col h-full">
      <div className="p-4 border-b border-white/10 flex items-center space-x-4 bg-black/20">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <Input 
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search Redis Keys..." 
            className="pl-9 bg-card/50 border-white/10 text-white"
          />
        </div>
      </div>
      
      <div className="flex-1 overflow-auto p-4 space-y-4">
        {filtered.map(m => (
          <div key={m.id} className="border border-white/10 rounded-lg bg-card overflow-hidden transition-all hover:border-white/20">
            <div className="bg-black/40 px-4 py-2 border-b border-white/5 flex justify-between items-center">
              <span className="font-mono text-sm text-primary font-bold">{m.id}</span>
              <div className="flex space-x-2">
                {editingKey === m.id ? (
                  <>
                    <button onClick={() => handleSaveEdit(m.id)} className="text-green-400 hover:text-green-300 transition-colors"><Save className="w-4 h-4" /></button>
                    <button onClick={() => setEditingKey(null)} className="text-muted-foreground hover:text-white transition-colors"><X className="w-4 h-4" /></button>
                  </>
                ) : (
                  <>
                    <button onClick={() => { setEditingKey(m.id); setEditContent(JSON.stringify(m.content, null, 2)); }} className="text-muted-foreground hover:text-white transition-colors"><Edit2 className="w-4 h-4" /></button>
                    <button onClick={() => handleDelete(m.id)} className="text-red-400 hover:text-red-300 transition-colors"><Trash2 className="w-4 h-4" /></button>
                  </>
                )}
              </div>
            </div>
            <div className="p-0">
              {editingKey === m.id ? (
                <textarea 
                  value={editContent}
                  onChange={e => setEditContent(e.target.value)}
                  className="w-full h-40 bg-[#050505] text-white p-4 font-mono text-sm resize-y outline-none"
                />
              ) : (
                <pre className="p-4 text-xs font-mono text-white/80 overflow-x-auto whitespace-pre-wrap">
                  {JSON.stringify(m.content, null, 2)}
                </pre>
              )}
            </div>
          </div>
        ))}
        {filtered.length === 0 && (
          <div className="text-center py-12 text-muted-foreground">No short-term memories found.</div>
        )}
      </div>
    </div>
  );
}
