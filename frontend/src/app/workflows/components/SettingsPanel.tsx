import React from 'react';
import { Node } from 'reactflow';
import { Settings2, X, Trash2, Bot } from 'lucide-react';
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";

interface SettingsPanelProps {
  node: Node | null;
  onUpdateNode: (id: string, data: any) => void;
  onDelete: (id: string) => void;
  onClose: () => void;
  onSaveAsCustom?: (node: Node) => void;
}

export default function SettingsPanel({ node, onUpdateNode, onDelete, onClose, onSaveAsCustom }: SettingsPanelProps) {
  if (!node) return null;

  const handleChange = (field: string, value: any) => {
    onUpdateNode(node.id, {
      ...node.data,
      [field]: value
    });
  };

  return (
    <aside className="w-80 border-l border-white/10 bg-card flex flex-col h-full absolute right-0 top-0 z-10 shadow-2xl animate-in slide-in-from-right-full">
      <div className="flex items-center justify-between p-4 border-b border-white/10">
        <div className="flex items-center gap-2 text-white">
          <Settings2 className="w-5 h-5 text-primary" />
          <h3 className="font-semibold">Node Settings</h3>
        </div>
        <button onClick={onClose} className="text-muted-foreground hover:text-white transition-colors">
          <X className="w-5 h-5" />
        </button>
      </div>

      <div className="p-4 flex flex-col gap-6 overflow-y-auto">
        <div className="space-y-2">
          <Label className="text-muted-foreground text-xs uppercase tracking-wider">Node Type</Label>
          <div className="px-3 py-2 bg-white/5 border border-white/10 rounded-md text-sm text-white capitalize font-medium">
            {node.type || 'orchestrator'} {['webhook', 'api', 'logic', 'database'].includes(node.type || '') ? 'Node' : 'Agent'}
          </div>
        </div>

        <div className="space-y-2">
          <Label className="text-muted-foreground">Node Label</Label>
          <Input 
            value={node.data.label || ''} 
            onChange={(e) => handleChange('label', e.target.value)}
            className="bg-black/20 border-white/10 text-white"
            placeholder="e.g. Code Reviewer"
          />
        </div>

        {(!['webhook', 'api', 'logic', 'database'].includes(node.type || '')) && (
          <>
            <div className="space-y-2">
              <Label className="text-muted-foreground">System Prompt Override</Label>
              <Textarea 
                value={node.data.systemPrompt || ''} 
                onChange={(e) => handleChange('systemPrompt', e.target.value)}
                className="bg-black/20 border-white/10 text-white min-h-[120px]"
                placeholder="Leave blank to use default agent prompt..."
              />
            </div>
            
            <div className="space-y-2">
              <Label className="text-muted-foreground">Assigned Tools (Comma separated)</Label>
              <Input 
                value={node.data.tools || ''} 
                onChange={(e) => handleChange('tools', e.target.value)}
                className="bg-black/20 border-white/10 text-white"
                placeholder="e.g. read_file, web_search"
              />
            </div>
            
            <div className="flex items-center space-x-2 pt-2">
              <input 
                type="checkbox" 
                id="requires_approval"
                checked={node.data.requires_approval || false}
                onChange={(e) => handleChange('requires_approval', e.target.checked)}
                className="w-4 h-4 rounded border-white/20 bg-black/20 text-cyan-500 focus:ring-cyan-500 focus:ring-offset-gray-900"
              />
              <Label htmlFor="requires_approval" className="text-white font-medium cursor-pointer">
                Require Human Approval (War Room)
              </Label>
            </div>
          </>
        )}

        {node.type === 'webhook' && (
          <div className="space-y-2">
            <Label className="text-muted-foreground">Webhook Trigger Event</Label>
            <Input 
              value={node.data.webhookEvent || ''} 
              onChange={(e) => handleChange('webhookEvent', e.target.value)}
              className="bg-black/20 border-white/10 text-white"
              placeholder="e.g. invoice.received"
            />
          </div>
        )}

        {node.type === 'api' && (
          <>
            <div className="space-y-2">
              <Label className="text-muted-foreground">HTTP Method</Label>
              <select 
                value={node.data.method || 'GET'} 
                onChange={(e) => handleChange('method', e.target.value)}
                className="w-full bg-black/20 border border-white/10 text-white rounded-md p-2 text-sm"
              >
                <option value="GET">GET</option>
                <option value="POST">POST</option>
                <option value="PUT">PUT</option>
                <option value="DELETE">DELETE</option>
              </select>
            </div>
            <div className="space-y-2">
              <Label className="text-muted-foreground">Endpoint URL</Label>
              <Input 
                value={node.data.url || ''} 
                onChange={(e) => handleChange('url', e.target.value)}
                className="bg-black/20 border-white/10 text-white"
                placeholder="https://api.example.com/data"
              />
            </div>
            <div className="space-y-2">
              <Label className="text-muted-foreground">JSON Body / Headers</Label>
              <Textarea 
                value={node.data.body || ''} 
                onChange={(e) => handleChange('body', e.target.value)}
                className="bg-black/20 border-white/10 text-white min-h-[80px] font-mono text-xs"
                placeholder='{"key": "value"}'
              />
            </div>
          </>
        )}

        {node.type === 'logic' && (
          <div className="space-y-2">
            <Label className="text-muted-foreground">Python Logic Condition</Label>
            <Textarea 
              value={node.data.condition || ''} 
              onChange={(e) => handleChange('condition', e.target.value)}
              className="bg-black/20 border-white/10 text-white font-mono text-sm"
              placeholder="e.g. data.amount > 500"
            />
            <p className="text-xs text-muted-foreground mt-1">If true, pipeline continues. If false, pipeline halts.</p>
          </div>
        )}

        {node.type === 'database' && (
          <>
            <div className="space-y-2">
              <Label className="text-muted-foreground">Action Type</Label>
              <select 
                value={node.data.dbAction || 'INSERT'} 
                onChange={(e) => handleChange('dbAction', e.target.value)}
                className="w-full bg-black/20 border border-white/10 text-white rounded-md p-2 text-sm"
              >
                <option value="INSERT">INSERT Record</option>
                <option value="UPDATE">UPDATE Record</option>
                <option value="SELECT">SELECT Data</option>
              </select>
            </div>
            <div className="space-y-2">
              <Label className="text-muted-foreground">Target Table</Label>
              <Input 
                value={node.data.table || ''} 
                onChange={(e) => handleChange('table', e.target.value)}
                className="bg-black/20 border-white/10 text-white"
                placeholder="e.g. invoices"
              />
            </div>
            <div className="space-y-2">
              <Label className="text-muted-foreground">Payload / Query JSON</Label>
              <Textarea 
                value={node.data.query || ''} 
                onChange={(e) => handleChange('query', e.target.value)}
                className="bg-black/20 border-white/10 text-white min-h-[80px] font-mono text-xs"
                placeholder='{"amount": 500, "status": "pending"}'
              />
            </div>
          </>
        )}
        
        {(!['webhook', 'api', 'logic', 'database'].includes(node.type || '')) && onSaveAsCustom && (
          <div className="pt-2 mb-2">
            <button
              onClick={() => onSaveAsCustom(node)}
              className="w-full flex items-center justify-center space-x-2 bg-primary/15 hover:bg-primary/25 text-primary border border-primary/30 hover:border-primary/50 py-2 rounded-md transition-all text-sm font-medium"
            >
              <Bot className="w-4 h-4" />
              <span>Save as Reusable Agent</span>
            </button>
          </div>
        )}

        <div className="pt-4 border-t border-white/10 mt-2">
          <button
            onClick={() => onDelete(node.id)}
            className="w-full flex items-center justify-center space-x-2 bg-red-500/10 hover:bg-red-500/20 text-red-500 border border-red-500/20 hover:border-red-500/40 py-2 rounded-md transition-colors text-sm font-medium"
          >
            <Trash2 className="w-4 h-4" />
            <span>Delete Node</span>
          </button>
        </div>
      </div>
    </aside>
  );
}
