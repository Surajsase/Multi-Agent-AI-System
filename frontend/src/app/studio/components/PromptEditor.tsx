import React from 'react';
import dynamic from 'next/dynamic';
import { Loader2 } from 'lucide-react';

const Editor = dynamic(() => import('@monaco-editor/react'), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full bg-[#1e1e1e] flex flex-col items-center justify-center text-muted-foreground text-xs space-y-1 py-12 border border-white/10 rounded-md">
      <Loader2 className="w-4 h-4 animate-spin text-primary" />
      <span>Loading prompt editor...</span>
    </div>
  )
});

interface PromptEditorProps {
  value: string;
  onChange: (value: string) => void;
}

export default function PromptEditor({ value, onChange }: PromptEditorProps) {
  return (
    <div className="h-full w-full rounded-md overflow-hidden border border-white/10">
      <Editor
        height="100%"
        defaultLanguage="markdown"
        theme="vs-dark"
        value={value}
        onChange={(val) => onChange(val || '')}
        options={{
          minimap: { enabled: false },
          fontSize: 14,
          wordWrap: 'on',
          padding: { top: 16, bottom: 16 },
          scrollBeyondLastLine: false,
          smoothScrolling: true,
          fontFamily: "'Inter', 'JetBrains Mono', monospace",
        }}
      />
    </div>
  );
}
