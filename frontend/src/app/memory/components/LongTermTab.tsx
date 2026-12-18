import { useState, useEffect } from 'react';
import { useAuthStore } from '@/lib/store/auth';
import { Search, Edit2, Trash2, Save, X, Database } from 'lucide-react';
import { Input } from '@/components/ui/input';

export default function LongTermTab() {
  const { token } = useAuthStore();
  const [memories, setMemories] = useState<any[]>([]);
  const [search, setSearch] = useState('');
  const [editingKey, setEditingKey] = useState<string | null>(null);
  const [editContent, setEditContent] = useState('');
  const [isUploading, setIsUploading] = useState(false);

  const fetchMemories = async () => {
    try {
      const res = await fetch('/api/v1/memory/list?memory_type=long', {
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
    if (!confirm('Are you sure you want to delete this long-term memory?')) return;
    try {
      await fetch(`/api/v1/memory/delete?key=${encodeURIComponent(key)}&memory_type=long`, {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${token}` }
      });
      fetchMemories();
    } catch (e) {
      console.error(e);
    }
  };

  const handleSaveEdit = async (key: string, oldMetadata: any) => {
    try {
      // In ChromaDB, the 'content' is text, but we structure it via PUT
      const payload = {
        content: editContent,
        metadata: oldMetadata
      };
      
      await fetch(`/api/v1/memory/update?key=${encodeURIComponent(key)}&memory_type=long`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify(payload)
      });
      setEditingKey(null);
      fetchMemories();
    } catch (e) {
      alert("Failed to update memory.");
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    
    setIsUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const res = await fetch('/api/v1/memory/upload', {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: formData
      });
      
      if (!res.ok) throw new Error("Upload failed");
      const data = await res.json();
      alert(data.message);
      fetchMemories();
    } catch (err) {
      console.error(err);
      alert("Failed to upload file to Knowledge Vault.");
    } finally {
      setIsUploading(false);
      // reset input
      e.target.value = '';
    }
  };

  // Filter by document content
  const filtered = memories.filter(m => (m.content || '').toLowerCase().includes(search.toLowerCase()));

  return (
    <div className="flex flex-col h-full">
      <div className="p-4 border-b border-white/10 flex items-center space-x-4 bg-black/20">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <Input 
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search Memory Documents..." 
            className="pl-9 bg-card/50 border-white/10 text-white"
          />
        </div>
        
        <div className="flex-1" />
        
        <div className="relative">
          <input 
            type="file" 
            id="knowledge-upload"
            accept=".pdf,.csv,.txt,.md,.py,.js"
            className="hidden"
            onChange={handleFileUpload}
            disabled={isUploading}
          />
          <label 
            htmlFor="knowledge-upload"
            className={`flex items-center space-x-2 px-4 py-2 rounded-lg cursor-pointer transition-colors ${
              isUploading 
                ? 'bg-primary/50 text-white cursor-not-allowed' 
                : 'bg-primary hover:bg-primary/80 text-white'
            }`}
          >
            {isUploading ? (
              <div className="w-4 h-4 border-2 border-white/20 border-t-white rounded-full animate-spin" />
            ) : (
              <Database className="w-4 h-4" />
            )}
            <span className="text-sm font-medium">
              {isUploading ? 'Ingesting...' : 'Upload Knowledge File'}
            </span>
          </label>
        </div>
      </div>
      
      <div className="flex-1 overflow-auto p-4 space-y-4">
        {filtered.map(m => (
          <div key={m.id} className="border border-white/10 rounded-lg bg-card overflow-hidden transition-all hover:border-white/20 flex flex-col">
            <div className="bg-black/40 px-4 py-2 border-b border-white/5 flex justify-between items-center">
              <div className="flex items-center space-x-2">
                <Database className="w-3 h-3 text-primary" />
                <span className="font-mono text-xs text-muted-foreground">{m.id}</span>
              </div>
              <div className="flex space-x-2">
                {editingKey === m.id ? (
                  <>
                    <button onClick={() => handleSaveEdit(m.id, m.metadata)} className="text-green-400 hover:text-green-300 transition-colors"><Save className="w-4 h-4" /></button>
                    <button onClick={() => setEditingKey(null)} className="text-muted-foreground hover:text-white transition-colors"><X className="w-4 h-4" /></button>
                  </>
                ) : (
                  <>
                    <button onClick={() => { setEditingKey(m.id); setEditContent(m.content); }} className="text-muted-foreground hover:text-white transition-colors"><Edit2 className="w-4 h-4" /></button>
                    <button onClick={() => handleDelete(m.metadata?.source_key || m.id)} className="text-red-400 hover:text-red-300 transition-colors"><Trash2 className="w-4 h-4" /></button>
                  </>
                )}
              </div>
            </div>
            
            <div className="flex divide-x divide-white/5">
              <div className="flex-1 p-0">
                {editingKey === m.id ? (
                  <textarea 
                    value={editContent}
                    onChange={e => setEditContent(e.target.value)}
                    className="w-full h-full min-h-[120px] bg-[#050505] text-white p-4 font-mono text-sm resize-y outline-none"
                  />
                ) : (
                  <div className="p-4 text-sm text-white/90 whitespace-pre-wrap leading-relaxed">
                    {m.content}
                  </div>
                )}
              </div>
              <div className="w-64 bg-black/20 p-4 border-l border-white/5 hidden md:block">
                <h4 className="text-xs uppercase tracking-wider text-muted-foreground mb-3 font-semibold">Metadata</h4>
                <div className="space-y-2">
                  {Object.entries(m.metadata || {}).map(([k, v]) => (
                    <div key={k} className="text-xs break-words">
                      <span className="text-primary/80 font-medium">{k}:</span> <span className="text-white/70">{String(v)}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        ))}
        {filtered.length === 0 && (
          <div className="text-center py-12 text-muted-foreground">No long-term memories found.</div>
        )}
      </div>
    </div>
  );
}
