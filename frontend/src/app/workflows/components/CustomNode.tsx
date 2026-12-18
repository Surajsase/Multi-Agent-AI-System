import React, { memo } from 'react';
import { Handle, Position, NodeProps } from 'reactflow';
import { Network, Search, PenTool, Code2, LineChart, Layers, Settings2, Globe, GitBranch, Database } from 'lucide-react';

const iconMap: Record<string, any> = {
  orchestrator: Network,
  research: Search,
  writer: PenTool,
  coder: Code2,
  analyst: LineChart,
  aggregator: Layers,
  webhook: Globe,
  api: Code2,
  logic: GitBranch,
  database: Database
};

const colorMap: Record<string, string> = {
  orchestrator: 'border-primary text-primary',
  research: 'border-blue-500 text-blue-500',
  writer: 'border-green-500 text-green-500',
  coder: 'border-purple-500 text-purple-500',
  analyst: 'border-orange-500 text-orange-500',
  aggregator: 'border-pink-500 text-pink-500',
  webhook: 'border-yellow-400 text-yellow-400',
  api: 'border-cyan-400 text-cyan-400',
  logic: 'border-orange-500 text-orange-500',
  database: 'border-emerald-500 text-emerald-500'
};

const CustomNode = ({ data, type, selected }: NodeProps) => {
  const Icon = iconMap[type || 'orchestrator'] || Network;
  const colorClass = colorMap[type || 'orchestrator'] || 'border-primary text-primary';

  return (
    <div className={`px-4 py-3 rounded-xl border ${selected ? 'border-primary shadow-[0_0_15px_rgba(80,37,208,0.5)]' : 'border-white/10'} bg-[#1e1e2d] min-w-[200px] transition-all`}>
      <Handle type="target" position={Position.Top} className="w-3 h-3 bg-white border-2 border-primary" />
      
      <div className="flex items-center gap-3">
        <div className={`p-2 rounded-lg border bg-white/5 ${colorClass}`}>
          <Icon className="w-5 h-5" />
        </div>
        <div className="flex flex-col">
          <span className="text-sm font-bold text-white">{data.label}</span>
          <span className="text-xs text-muted-foreground capitalize">{type} Agent</span>
        </div>
      </div>

      <Handle type="source" position={Position.Bottom} className="w-3 h-3 bg-white border-2 border-primary" />
    </div>
  );
};

export default memo(CustomNode);
