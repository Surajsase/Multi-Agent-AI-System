import { useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Cpu, TerminalSquare, Database, Wrench } from 'lucide-react';

interface TracePanelProps {
  trace: any[];
  tokenUsage: any;
  tools: any[];
}

export function TracePanel({ trace, tokenUsage, tools }: TracePanelProps) {
  return (
    <Card className="flex flex-col h-full glass-panel border-white/10 shadow-xl overflow-hidden relative">
      <CardHeader className="bg-black/20 border-b border-white/5 pb-4">
        <CardTitle className="text-sm font-medium tracking-wide flex justify-between">
          <span>Observability</span>
          <div className="flex gap-4 text-xs text-muted-foreground">
            <span className="flex items-center gap-1"><Cpu size={12}/> Tokens: {tokenUsage?.total_tokens || 0}</span>
          </div>
        </CardTitle>
      </CardHeader>
      
      <Tabs defaultValue="trace" className="flex-1 flex flex-col h-full">
        <div className="px-4 pt-4">
          <TabsList className="grid w-full grid-cols-3 bg-black/40">
            <TabsTrigger value="trace" className="text-xs data-[state=active]:bg-primary/20"><TerminalSquare size={14} className="mr-2"/> Trace</TabsTrigger>
            <TabsTrigger value="tools" className="text-xs data-[state=active]:bg-primary/20"><Wrench size={14} className="mr-2"/> Tools</TabsTrigger>
            <TabsTrigger value="metrics" className="text-xs data-[state=active]:bg-primary/20"><Cpu size={14} className="mr-2"/> Metrics</TabsTrigger>
          </TabsList>
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          <TabsContent value="trace" className="m-0 h-full">
            {trace.length === 0 ? (
              <div className="h-full flex items-center justify-center text-muted-foreground text-sm">
                No execution trace available.
              </div>
            ) : (
              <div className="space-y-4">
                {trace.map((step, i) => (
                  <div key={i} className="border border-white/10 rounded-lg overflow-hidden bg-black/20">
                    <div className="bg-white/5 px-3 py-2 border-b border-white/10 flex justify-between items-center">
                      <span className="text-xs font-bold text-primary uppercase tracking-wider">{step.phase}</span>
                    </div>
                    <div className="p-3">
                      <pre className="text-xs text-muted-foreground whitespace-pre-wrap font-mono break-words">
                        {typeof step.output === 'object' ? JSON.stringify(step.output, null, 2) : String(step.output)}
                      </pre>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </TabsContent>

          <TabsContent value="tools" className="m-0 h-full">
            {tools.length === 0 ? (
              <div className="h-full flex items-center justify-center text-muted-foreground text-sm">
                No tools utilized.
              </div>
            ) : (
              <div className="space-y-3">
                {tools.map((tool, i) => (
                  <div key={i} className="p-3 border border-white/10 rounded-lg bg-black/20 flex gap-3 items-center">
                    <div className="w-8 h-8 rounded-full bg-primary/20 text-primary flex items-center justify-center shrink-0">
                      <Wrench size={14} />
                    </div>
                    <div>
                      <h4 className="text-sm font-medium">{tool.name}</h4>
                      <p className="text-xs text-muted-foreground">{tool.description}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </TabsContent>

          <TabsContent value="metrics" className="m-0 h-full">
            <div className="space-y-4">
              <div className="p-4 border border-white/10 rounded-lg bg-black/20 space-y-4">
                <h4 className="text-sm font-medium border-b border-white/10 pb-2">LLM Token Usage</h4>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-xs text-muted-foreground">Prompt Tokens</p>
                    <p className="text-xl font-mono text-emerald-400">{tokenUsage?.prompt_tokens || 0}</p>
                  </div>
                  <div>
                    <p className="text-xs text-muted-foreground">Completion Tokens</p>
                    <p className="text-xl font-mono text-cyan-400">{tokenUsage?.completion_tokens || 0}</p>
                  </div>
                  <div className="col-span-2 pt-2 border-t border-white/10">
                    <p className="text-xs text-muted-foreground">Total Tokens</p>
                    <p className="text-2xl font-mono text-primary">{tokenUsage?.total_tokens || 0}</p>
                  </div>
                </div>
              </div>
            </div>
          </TabsContent>
        </div>
      </Tabs>
    </Card>
  );
}
