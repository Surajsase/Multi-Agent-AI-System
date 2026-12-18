import React from 'react';
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";

interface MemoryConfiguratorProps {
  enabled: boolean;
  onToggle: (val: boolean) => void;
}

export default function MemoryConfigurator({ enabled, onToggle }: MemoryConfiguratorProps) {
  return (
    <div className="h-full w-full flex flex-col space-y-6">
      <div className="mb-4">
        <h3 className="text-sm font-medium text-white mb-1">Agent Memory Configuration</h3>
        <p className="text-xs text-muted-foreground">
          Configure how this agent retains context across interactions and workflow steps.
        </p>
      </div>
      
      <div className="flex flex-row items-center justify-between rounded-lg border border-white/10 p-4 bg-white/5">
        <div className="space-y-0.5">
          <Label className="text-base font-medium text-white">Enable Long-term Memory</Label>
          <p className="text-sm text-muted-foreground">
            Allow this agent to read from and write to the vector database for stateful interactions.
          </p>
        </div>
        <Switch
          checked={enabled}
          onCheckedChange={onToggle}
        />
      </div>

      {enabled && (
        <div className="rounded-lg border border-primary/20 p-4 bg-primary/5">
          <p className="text-sm text-primary/80">
            Memory is active. The agent will automatically retrieve relevant past context 
            before generating a response, and summarize its output into the global state.
          </p>
        </div>
      )}
    </div>
  );
}
