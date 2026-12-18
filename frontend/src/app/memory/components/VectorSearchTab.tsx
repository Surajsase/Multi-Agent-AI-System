import { useState } from 'react';
import { useAuthStore } from '@/lib/store/auth';
import { Search, Sparkles, Database } from 'lucide-react';
import { Input } from '@/components/ui/input';

export default function VectorSearchTab() {
  const { token } = useAuthStore();
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<{ id: string, document: string, metadata: any, distance: number }[]>([]);
  const [isSearching, setIsSearching] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setIsSearching(true);
    try {
      const res = await fetch(`/api/v1/memory/retrieve?query_or_key=${encodeURIComponent(query)}&memory_type=long&n_results=5`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        const rawResults = data.results;
        
        // Transform ChromaDB results to a flat array
        const formatted = [];
        if (rawResults.ids && rawResults.ids[0]) {
          for (let i = 0; i < rawResults.ids[0].length; i++) {
            formatted.push({
              id: rawResults.ids[0][i],
              document: rawResults.documents[0][i],
              metadata: rawResults.metadatas[0][i],
              distance: rawResults.distances ? rawResults.distances[0][i] : 0
            });
          }
        }
        setResults(formatted);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-black/10">
      <div className="p-12 border-b border-white/10 flex flex-col items-center justify-center bg-gradient-to-b from-primary/5 to-transparent relative overflow-hidden">
        
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-primary/10 via-transparent to-transparent pointer-events-none"></div>

        <div className="relative z-10 w-full max-w-2xl text-center space-y-6">
          <div className="inline-flex items-center space-x-2 bg-primary/20 text-primary px-3 py-1 rounded-full text-xs font-bold border border-primary/30">
            <Sparkles className="w-4 h-4" />
            <span>AI Semantic Search</span>
          </div>
          <h2 className="text-3xl font-bold text-white tracking-tight">Search Agent Long-Term Memory</h2>
          <p className="text-muted-foreground">Retrieve conceptually similar insights and data using vector embeddings.</p>
          
          <form onSubmit={handleSearch} className="relative mt-8 group">
            <Search className={`absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 transition-colors ${query ? 'text-primary' : 'text-muted-foreground group-focus-within:text-primary'}`} />
            <Input 
              value={query}
              onChange={e => setQuery(e.target.value)}
              placeholder="e.g., 'What were the latest findings on Quantum Computing?'" 
              className="pl-12 pr-24 py-6 text-lg bg-card/80 border-white/20 text-white rounded-2xl shadow-2xl backdrop-blur-xl transition-all focus:border-primary/50 focus:ring-4 focus:ring-primary/20"
            />
            <button 
              type="submit" 
              disabled={isSearching || !query}
              className="absolute right-2 top-1/2 -translate-y-1/2 bg-primary text-white px-6 py-2 rounded-xl font-semibold transition-all hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isSearching ? 'Searching...' : 'Search'}
            </button>
          </form>
        </div>
      </div>
      
      <div className="flex-1 overflow-auto p-6 lg:p-12 max-w-5xl mx-auto w-full">
        {results.length > 0 ? (
          <div className="space-y-6">
            <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wider mb-4">Top Matches</h3>
            {results.map((r, idx) => (
              <div key={idx} className="border border-white/10 rounded-xl bg-card p-6 shadow-lg hover:border-primary/30 transition-colors relative overflow-hidden group">
                <div className="absolute top-0 left-0 w-1 h-full bg-primary/50 group-hover:bg-primary transition-colors"></div>
                
                <div className="flex justify-between items-start mb-4">
                  <div className="flex items-center space-x-2">
                    <Database className="w-4 h-4 text-primary" />
                    <span className="font-mono text-xs text-muted-foreground">ID: {r.id}</span>
                  </div>
                  <div className="bg-primary/10 text-primary text-xs px-2 py-1 rounded font-mono font-bold border border-primary/20">
                    Distance: {r.distance.toFixed(4)}
                  </div>
                </div>
                
                <div className="text-white/90 text-sm leading-relaxed whitespace-pre-wrap mb-4 bg-black/20 p-4 rounded-lg border border-white/5">
                  {r.document}
                </div>
                
                {Object.keys(r.metadata || {}).length > 0 && (
                  <div className="flex flex-wrap gap-2 mt-4 pt-4 border-t border-white/5">
                    {Object.entries(r.metadata).map(([k, v]) => (
                      <div key={k} className="bg-white/5 border border-white/10 px-2 py-1 rounded text-xs">
                        <span className="text-muted-foreground">{k}:</span> <span className="text-white/80">{String(v)}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        ) : query && !isSearching ? (
          <div className="text-center py-20 text-muted-foreground">
            <Database className="w-12 h-12 mx-auto mb-4 opacity-20" />
            <p>No semantic matches found for your query.</p>
          </div>
        ) : (
          <div className="flex h-full items-center justify-center opacity-30">
            <Sparkles className="w-24 h-24 text-primary" />
          </div>
        )}
      </div>
    </div>
  );
}
