import React from 'react';
import dynamic from 'next/dynamic';
import { Loader2 } from 'lucide-react';

const Editor = dynamic(() => import('@monaco-editor/react'), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full bg-[#1e1e1e] flex flex-col items-center justify-center text-muted-foreground text-xs space-y-1 py-12 border border-white/10 rounded-md">
      <Loader2 className="w-4 h-4 animate-spin text-primary" />
      <span>Loading tool configurator...</span>
    </div>
  )
});

interface ToolConfiguratorProps {
  value: string;
  onChange: (value: string) => void;
}

export default function ToolConfigurator({ value, onChange }: ToolConfiguratorProps) {
  return (
    <div className="h-full w-full flex flex-col">
      <div className="mb-4">
        <h3 className="text-sm font-medium text-white mb-1">Attached Tools</h3>
        <p className="text-xs text-muted-foreground">
          Define an array of tool names this agent can access (e.g., `["web_search", "file_reader"]`).
        </p>
      </div>
      <div className="flex-1 rounded-md overflow-hidden border border-white/10">
        <Editor
          height="100%"
          defaultLanguage="json"
          theme="vs-dark"
          value={value}
          onChange={(val) => onChange(val || '[]')}
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            formatOnPaste: true,
            padding: { top: 16, bottom: 16 },
            scrollBeyondLastLine: false,
          }}
        />
      </div>
    </div>
  );
}
