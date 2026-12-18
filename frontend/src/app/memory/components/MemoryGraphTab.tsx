import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useAuthStore } from '@/lib/store/auth';
import { Search, Sliders, X, Edit2, Save, Trash2 } from 'lucide-react';
import { Input } from '@/components/ui/input';

interface MemoryNode {
  id: string;
  x: number;
  y: number;
  vx: number;
  vy: number;
  radius: number;
  content: string;
  metadata: any;
  type: 'memory' | 'query';
  isDragging?: boolean;
}

interface MemoryLink {
  source: MemoryNode;
  target: MemoryNode;
  strength: number;
  type: 'semantic' | 'document' | 'query';
}

interface SonarPulse {
  x: number;
  y: number;
  radius: number;
  maxRadius: number;
  opacity: number;
}



export default function MemoryGraphTab() {
  const { token } = useAuthStore();
  const [memories, setMemories] = useState<any[]>([]);
  const [nodes, setNodes] = useState<MemoryNode[]>([]);
  const [links, setLinks] = useState<MemoryLink[]>([]);
  
  const [similarityThreshold, setSimilarityThreshold] = useState<number>(0.1);
  const [searchQuery, setSearchQuery] = useState('');
  
  const [selectedNode, setSelectedNode] = useState<MemoryNode | null>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [editContent, setEditContent] = useState('');
  
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });

  const canvasRef = useRef<SVGSVGElement>(null);
  const animationRef = useRef<number>(0);
  
  // Physics Refs
  const nodesRef = useRef<MemoryNode[]>([]);
  const linksRef = useRef<MemoryLink[]>([]);
  
  // Dragging state
  const dragNodeRef = useRef<MemoryNode | null>(null);

  // Sonar Effects
  const [sonarPulses, setSonarPulses] = useState<SonarPulse[]>([]);
  const [highlightedNodes, setHighlightedNodes] = useState<Set<string>>(new Set());

  // Fetch memories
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

  // Initialize nodes and links when memories or threshold change
  useEffect(() => {
    const width = canvasRef.current?.clientWidth || 800;
    const height = canvasRef.current?.clientHeight || 600;

    // Create memory nodes (keep existing positions if possible)
    const newNodes: MemoryNode[] = memories.map((m) => {
      const existingNode = nodesRef.current.find(n => n.id === m.id);
      return existingNode ? { ...existingNode, content: String(m.content || ''), metadata: m.metadata || {} } : {
        id: m.id,
        x: Math.random() * width,
        y: Math.random() * height,
        vx: 0,
        vy: 0,
        radius: 12,
        content: String(m.content || ''),
        metadata: m.metadata || {},
        type: 'memory'
      };
    });

    // Create links based on document membership and semantic similarity
    const newLinks: MemoryLink[] = [];
    
    for (let i = 0; i < newNodes.length; i++) {
      for (let j = i + 1; j < newNodes.length; j++) {
        const nodeA = newNodes[i];
        const nodeB = newNodes[j];
        
        // Document Link (Strong)
        const docA = nodeA.metadata.source_key;
        const docB = nodeB.metadata.source_key;
        if (docA && docB && docA === docB) {
          newLinks.push({ source: nodeA, target: nodeB, strength: 0.8, type: 'document' });
        }
      }
    }

    nodesRef.current = newNodes;
    linksRef.current = newLinks;
    setNodes([...newNodes]);
    setLinks([...newLinks]);
  }, [memories, similarityThreshold]);

  // Physics Engine
  const updatePhysics = useCallback(() => {
    const width = canvasRef.current?.clientWidth || 800;
    const height = canvasRef.current?.clientHeight || 600;
    
    const K_r = 5000; // Repulsion constant
    const K_s = 0.05;  // Spring constant
    const damping = 0.85;

    const currentNodes = nodesRef.current;
    const currentLinks = linksRef.current;

    // Apply forces
    for (let i = 0; i < currentNodes.length; i++) {
      const nodeA = currentNodes[i];
      if (nodeA.isDragging) continue;

      let fx = 0;
      let fy = 0;

      // 1. Repulsion force (Coulomb's Law)
      for (let j = 0; j < currentNodes.length; j++) {
        if (i === j) continue;
        const nodeB = currentNodes[j];
        const dx = nodeA.x - nodeB.x;
        const dy = nodeA.y - nodeB.y;
        // Clamp distance to prevent division by zero or infinite forces
        const distSq = Math.max(1, dx * dx + dy * dy);
        const dist = Math.sqrt(distSq);
        
        if (dist < 200) {
          const force = K_r / distSq;
          fx += (dx / dist) * force;
          fy += (dy / dist) * force;
        }
      }

      // 2. Attraction force (Hooke's Law for edges)
      currentLinks.forEach(link => {
        if (link.source === nodeA || link.target === nodeA) {
          const other = link.source === nodeA ? link.target : link.source;
          const dx = other.x - nodeA.x;
          const dy = other.y - nodeA.y;
          const dist = Math.sqrt(dx * dx + dy * dy) || 1;
          
          const idealDist = link.type === 'document' ? 50 : 100;
          const force = K_s * (dist - idealDist) * link.strength;
          
          fx += (dx / dist) * force;
          fy += (dy / dist) * force;
        }
      });

      // 3. Center gravity
      const dxCenter = width / 2 - nodeA.x;
      const dyCenter = height / 2 - nodeA.y;
      fx += dxCenter * 0.01;
      fy += dyCenter * 0.01;

      // Update velocity and position
      nodeA.vx = (nodeA.vx + fx) * damping;
      nodeA.vy = (nodeA.vy + fy) * damping;
      
      // Speed limit
      const speed = Math.sqrt(nodeA.vx * nodeA.vx + nodeA.vy * nodeA.vy);
      if (speed > 10) {
        nodeA.vx = (nodeA.vx / speed) * 10;
        nodeA.vy = (nodeA.vy / speed) * 10;
      }

      nodeA.x += nodeA.vx;
      nodeA.y += nodeA.vy;

      // Bounds
      nodeA.x = Math.max(20, Math.min(width - 20, nodeA.x));
      nodeA.y = Math.max(20, Math.min(height - 20, nodeA.y));
    }

    setNodes([...currentNodes]);
    
    // Update sonar pulses
    setSonarPulses(prev => 
      prev.map(p => ({
        ...p,
        radius: p.radius + 5,
        opacity: Math.max(0, 1 - p.radius / p.maxRadius)
      })).filter(p => p.opacity > 0)
    );

    animationRef.current = requestAnimationFrame(updatePhysics);
  }, []);

  useEffect(() => {
    animationRef.current = requestAnimationFrame(updatePhysics);
    return () => cancelAnimationFrame(animationRef.current!);
  }, [updatePhysics]);

  // Drag Handlers
  const handleMouseDown = (e: React.MouseEvent<SVGGElement>, node: MemoryNode) => {
    e.stopPropagation();
    dragNodeRef.current = node;
    node.isDragging = true;
    setSelectedNode(node);
  };

  const handleMouseMove = (e: React.MouseEvent<SVGSVGElement>) => {
    if (!dragNodeRef.current || !canvasRef.current) return;
    
    const svgRect = canvasRef.current.getBoundingClientRect();
    
    // Calculate position considering pan and zoom
    const svgX = (e.clientX - svgRect.left - pan.x) / zoom;
    const svgY = (e.clientY - svgRect.top - pan.y) / zoom;
    
    dragNodeRef.current.x = svgX;
    dragNodeRef.current.y = svgY;
    dragNodeRef.current.vx = 0;
    dragNodeRef.current.vy = 0;
  };

  const handleMouseUp = () => {
    if (dragNodeRef.current) {
      dragNodeRef.current.isDragging = false;
      dragNodeRef.current = null;
    }
  };
  
  // Background Pan Handlers
  const [isPanning, setIsPanning] = useState(false);
  const [startPan, setStartPan] = useState({ x: 0, y: 0 });

  const handleBgMouseDown = (e: React.MouseEvent<SVGSVGElement>) => {
    setIsPanning(true);
    setStartPan({ x: e.clientX - pan.x, y: e.clientY - pan.y });
    setSelectedNode(null); // click bg to deselect
  };

  const handleBgMouseMove = (e: React.MouseEvent<SVGSVGElement>) => {
    if (isPanning) {
      setPan({
        x: e.clientX - startPan.x,
        y: e.clientY - startPan.y
      });
    } else {
      handleMouseMove(e);
    }
  };

  const handleBgMouseUp = () => {
    setIsPanning(false);
    handleMouseUp();
  };

  // Run RAG Sonar Query
  const handleQuery = () => {
    if (!searchQuery.trim()) {
      setHighlightedNodes(new Set());
      return;
    }

    const width = canvasRef.current?.clientWidth || 800;
    const height = canvasRef.current?.clientHeight || 600;
    const cx = width / 2;
    const cy = height / 2;

    // Find highlighted nodes based on simple text match for now
    // (In a real app, this might hit an embedding endpoint and return top-k)
    const queryWords = searchQuery.toLowerCase().split(/\W+/).filter(Boolean);
    const highlighted = new Set<string>();
    
    nodesRef.current.forEach(node => {
      const nodeContent = node.content.toLowerCase();
      if (queryWords.some(w => nodeContent.includes(w))) {
        highlighted.add(node.id);
      }
    });

    setHighlightedNodes(highlighted);

    // Create sonar pulse effect
    setSonarPulses(prev => [
      ...prev,
      { x: cx, y: cy, radius: 0, maxRadius: Math.max(width, height), opacity: 1 }
    ]);
  };

  // Node Actions
  const handleSaveEdit = async () => {
    if (!selectedNode) return;
    try {
      const payload = {
        content: editContent,
        metadata: selectedNode.metadata
      };
      
      await fetch(`/api/v1/memory/update?key=${encodeURIComponent(selectedNode.id)}&memory_type=long`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify(payload)
      });
      setIsEditing(false);
      fetchMemories();
    } catch (e) {
      alert("Failed to update memory.");
    }
  };

  const handleDeleteNode = async () => {
    if (!selectedNode) return;
    if (!confirm('Are you sure you want to delete this memory node?')) return;
    try {
      await fetch(`/api/v1/memory/delete?key=${encodeURIComponent(selectedNode.id)}&memory_type=long`, {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${token}` }
      });
      setSelectedNode(null);
      fetchMemories();
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="flex w-full h-[calc(100vh-140px)] relative overflow-hidden bg-[#020202]">
      
      {nodes.length === 0 && (
        <div className="absolute inset-0 flex flex-col items-center justify-center z-0 pointer-events-none text-muted-foreground">
          <div className="w-16 h-16 border-2 border-dashed border-white/20 rounded-full flex items-center justify-center mb-4">
            <Search className="w-6 h-6 text-white/20" />
          </div>
          <p className="text-sm font-medium">No long-term memories found.</p>
          <p className="text-xs text-white/40 mt-1">Upload a document to populate the Knowledge Graph Map.</p>
        </div>
      )}

      {/* Top Controls Overlay */}
      <div className="absolute top-4 left-4 z-10 p-4 bg-black/40 backdrop-blur-md border border-white/10 rounded-xl shadow-2xl space-y-4 w-80">
        {/* Removed Semantic Slider */}
        <div className="pt-2 border-t border-white/10">
          <h3 className="text-white/90 font-semibold mb-2 text-sm flex items-center">
            <Search className="w-4 h-4 mr-2 text-primary" />
            RAG Sonar Query
          </h3>
          <div className="flex space-x-2">
            <Input 
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleQuery()}
              placeholder="Query memory..." 
              className="bg-black/50 border-white/10 h-8 text-sm"
            />
            <button 
              onClick={handleQuery}
              className="px-3 bg-primary hover:bg-primary/80 text-white rounded-md text-xs font-medium transition-colors"
            >
              Ping
            </button>
          </div>
        </div>
      </div>

      {/* Zoom Controls Overlay */}
      <div className="absolute bottom-4 left-4 z-10 flex space-x-2">
        <button onClick={() => setZoom(z => Math.min(z + 0.2, 3))} className="px-3 py-1 bg-black/40 backdrop-blur hover:bg-white/10 border border-white/10 rounded-lg text-white font-mono transition-colors">
          +
        </button>
        <button onClick={() => setZoom(z => Math.max(z - 0.2, 0.2))} className="px-3 py-1 bg-black/40 backdrop-blur hover:bg-white/10 border border-white/10 rounded-lg text-white font-mono transition-colors">
          -
        </button>
        <button onClick={() => { setZoom(1); setPan({ x: 0, y: 0 }); }} className="px-3 py-1 bg-black/40 backdrop-blur hover:bg-white/10 border border-white/10 rounded-lg text-white text-xs font-medium transition-colors">
          RESET
        </button>
      </div>

      {/* Main SVG Canvas */}
      <svg 
        ref={canvasRef}
        className="w-full h-full cursor-grab active:cursor-grabbing"
        onMouseDown={handleBgMouseDown}
        onMouseMove={handleBgMouseMove}
        onMouseUp={handleBgMouseUp}
        onMouseLeave={handleBgMouseUp}
      >
        <defs>
          <filter id="glow">
            <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
            <feMerge>
              <feMergeNode in="coloredBlur"/>
              <feMergeNode in="SourceGraphic"/>
            </feMerge>
          </filter>
        </defs>

        <g transform={`translate(${pan.x}, ${pan.y}) scale(${zoom})`}>
          {/* Sonar Pulses */}
          {sonarPulses.map((pulse, i) => (
            <circle
              key={i}
              cx={pulse.x}
              cy={pulse.y}
              r={pulse.radius}
              fill="none"
              stroke="rgba(var(--primary-rgb, 59, 130, 246), 1)"
              strokeWidth="2"
              opacity={pulse.opacity}
              style={{ pointerEvents: 'none' }}
            />
          ))}

          {/* Links */}
          {links.map((link, i) => {
            const isHighlighted = highlightedNodes.has(link.source.id) || highlightedNodes.has(link.target.id);
            return (
              <line
                key={i}
                x1={link.source.x}
                y1={link.source.y}
                x2={link.target.x}
                y2={link.target.y}
                stroke={link.type === 'document' ? 'rgba(255,255,255,0.2)' : 'rgba(100, 150, 255, 0.15)'}
                strokeWidth={link.type === 'document' ? 2 : 1}
                strokeDasharray={link.type === 'semantic' ? '4 4' : 'none'}
                opacity={highlightedNodes.size === 0 || isHighlighted ? 1 : 0.1}
                className="transition-opacity duration-300"
              />
            );
          })}

          {/* Nodes */}
          {nodes.map(node => {
            const isSelected = selectedNode?.id === node.id;
            const isHighlighted = highlightedNodes.has(node.id);
            const isFaded = highlightedNodes.size > 0 && !isHighlighted;
            
            return (
              <g 
                key={node.id} 
                transform={`translate(${node.x}, ${node.y})`}
                className="cursor-pointer transition-opacity duration-300"
                opacity={isFaded ? 0.2 : 1}
                onMouseDown={(e) => {
                  handleMouseDown(e, node);
                  setEditContent(node.content);
                }}
              >
                <circle
                  r={isSelected ? node.radius * 1.5 : node.radius}
                  fill={isHighlighted ? '#3b82f6' : '#222'}
                  stroke={isSelected ? '#fff' : isHighlighted ? '#60a5fa' : '#555'}
                  strokeWidth={isSelected || isHighlighted ? 2 : 1}
                  filter={isHighlighted ? 'url(#glow)' : ''}
                  className="transition-all duration-200"
                />
                
                {isSelected && (
                  <circle
                    r={node.radius * 2}
                    fill="none"
                    stroke="#fff"
                    strokeWidth="1"
                    strokeDasharray="4 4"
                    className="animate-spin-slow"
                  />
                )}
                
                {/* Node Label Preview (Optional) */}
                {zoom > 1.2 && !isFaded && (
                  <text
                    y={node.radius + 15}
                    textAnchor="middle"
                    fill="white"
                    fontSize="8"
                    className="pointer-events-none select-none drop-shadow-md"
                  >
                    {node.content.substring(0, 15)}...
                  </text>
                )}
              </g>
            );
          })}
        </g>
      </svg>

      {/* Right Detail Drawer */}
      <div 
        className={`absolute top-0 right-0 h-full w-96 bg-card border-l border-white/10 shadow-2xl transform transition-transform duration-300 ease-in-out flex flex-col z-20 ${
          selectedNode ? 'translate-x-0' : 'translate-x-full'
        }`}
      >
        <div className="p-4 border-b border-white/10 flex justify-between items-center bg-black/40">
          <h3 className="text-white font-semibold flex items-center">
            Memory Details
          </h3>
          <div className="flex space-x-2">
            {isEditing ? (
              <button onClick={handleSaveEdit} className="p-1.5 text-green-400 hover:bg-green-400/10 rounded transition-colors"><Save className="w-4 h-4" /></button>
            ) : (
              <button onClick={() => setIsEditing(true)} className="p-1.5 text-muted-foreground hover:text-white hover:bg-white/10 rounded transition-colors"><Edit2 className="w-4 h-4" /></button>
            )}
            <button onClick={handleDeleteNode} className="p-1.5 text-red-400 hover:bg-red-400/10 rounded transition-colors"><Trash2 className="w-4 h-4" /></button>
            <button onClick={() => { setSelectedNode(null); setIsEditing(false); }} className="p-1.5 text-muted-foreground hover:text-white hover:bg-white/10 rounded transition-colors"><X className="w-4 h-4" /></button>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-6">
          <div>
            <h4 className="text-xs uppercase tracking-wider text-muted-foreground mb-2 font-semibold">Content</h4>
            {isEditing ? (
              <textarea 
                value={editContent}
                onChange={e => setEditContent(e.target.value)}
                className="w-full h-48 bg-black/50 text-white p-3 font-mono text-sm border border-white/10 rounded-lg outline-none focus:border-primary transition-colors resize-y"
              />
            ) : (
              <div className="p-3 bg-black/20 rounded-lg text-sm text-white/90 whitespace-pre-wrap leading-relaxed border border-white/5">
                {selectedNode?.content}
              </div>
            )}
          </div>

          <div>
            <h4 className="text-xs uppercase tracking-wider text-muted-foreground mb-2 font-semibold">Metadata</h4>
            <div className="bg-black/20 rounded-lg p-3 border border-white/5 space-y-2">
              {selectedNode?.metadata && Object.keys(selectedNode.metadata).length > 0 ? (
                Object.entries(selectedNode.metadata).map(([k, v]) => (
                  <div key={k} className="text-xs break-words grid grid-cols-3 gap-2 border-b border-white/5 pb-2 last:border-0 last:pb-0">
                    <span className="text-primary/80 font-medium col-span-1">{k}</span> 
                    <span className="text-white/70 col-span-2">{String(v)}</span>
                  </div>
                ))
              ) : (
                <div className="text-xs text-muted-foreground">No metadata available</div>
              )}
            </div>
          </div>
          
          <div className="pt-4 border-t border-white/5">
             <div className="text-xs text-muted-foreground">
               <strong>ID:</strong> <span className="font-mono">{selectedNode?.id}</span>
             </div>
          </div>
        </div>
      </div>

    </div>
  );
}
