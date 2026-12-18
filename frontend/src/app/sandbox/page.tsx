"use client";

import { useState } from 'react';
import dynamic from 'next/dynamic';
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Code, Save, Play, Loader2 } from "lucide-react";

const Editor = dynamic(() => import('@monaco-editor/react'), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full bg-[#1e1e1e] flex flex-col items-center justify-center text-muted-foreground text-sm space-y-2">
      <Loader2 className="w-6 h-6 animate-spin text-primary" />
      <span>Loading IDE Component...</span>
    </div>
  )
});

const DEFAULT_CODE = `from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class CustomAgent(BaseAgent):
    """
    A newly minted agent deployed from the Nexus Sandbox.
    """
    def __init__(self):
        super().__init__(name="CustomAgent")

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        return task_input

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan.get("task", "Analyze the data")
        
        system_prompt = '''
        You are a Custom AI Agent. Perform the task efficiently.
        Output JSON matching: {"status": "success", "result": "..."}
        '''
        
        result = await generate_json(system_prompt, f"Task: {task}")
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "result" in result
`;

export default function AgentSandbox() {
  const [code, setCode] = useState(DEFAULT_CODE);

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)]">
      <header className="p-6 border-b border-white/10 glass-panel flex justify-between items-center z-10">
        <div>
          <h2 className="text-2xl font-bold flex items-center space-x-2">
            <Code className="text-primary w-6 h-6" />
            <span>Agent Sandbox</span>
          </h2>
          <p className="text-muted-foreground text-sm mt-1">Develop and deploy specialized agents in real-time</p>
        </div>
        <div className="flex space-x-3">
          <Button variant="outline" className="border-white/20 hover:bg-white/10">
            <Save className="w-4 h-4 mr-2" />
            Save Draft
          </Button>
          <Button className="bg-primary hover:bg-primary/80 text-white shadow-[0_0_15px_rgba(100,50,255,0.5)]">
            <Play className="w-4 h-4 mr-2" />
            Deploy Agent
          </Button>
        </div>
      </header>

      <main className="flex-1 flex overflow-hidden p-6 gap-6 relative">
        <Card className="flex-1 glass-panel border-white/10 shadow-2xl flex flex-col z-10 overflow-hidden">
          <CardHeader className="bg-black/20 border-b border-white/5 pb-4">
            <CardTitle className="text-sm font-medium tracking-wide flex justify-between">
              <span>custom_agent.py</span>
              <span className="text-emerald-400 text-xs px-2 py-1 bg-emerald-400/10 rounded-full">Python 3.10</span>
            </CardTitle>
          </CardHeader>
          <div className="flex-1 w-full bg-[#1e1e1e]">
            <Editor
              height="100%"
              defaultLanguage="python"
              theme="vs-dark"
              value={code}
              onChange={(value) => setCode(value || "")}
              options={{
                minimap: { enabled: false },
                fontSize: 14,
                fontFamily: "var(--font-mono)",
                padding: { top: 16 },
                scrollBeyondLastLine: false,
                smoothScrolling: true,
                cursorBlinking: "smooth",
                cursorSmoothCaretAnimation: "on",
                formatOnPaste: true,
              }}
            />
          </div>
        </Card>
        
        <aside className="w-80 flex flex-col gap-6 z-10">
          <Card className="glass-panel border-white/10 shadow-xl flex-1">
            <CardHeader>
              <CardTitle className="text-lg">Agent Config</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-xs text-muted-foreground uppercase tracking-wider">Agent Name</label>
                <input type="text" className="w-full mt-1 bg-black/40 border border-white/10 rounded-md p-2 text-sm focus:outline-none focus:border-primary transition-colors" defaultValue="CustomAgent" />
              </div>
              <div>
                <label className="text-xs text-muted-foreground uppercase tracking-wider">Base Model</label>
                <select className="w-full mt-1 bg-black/40 border border-white/10 rounded-md p-2 text-sm focus:outline-none focus:border-primary transition-colors">
                  <option>llama-3.3-70b-versatile</option>
                  <option>gpt-4o</option>
                  <option>claude-3-5-sonnet</option>
                </select>
              </div>
              <div>
                <label className="text-xs text-muted-foreground uppercase tracking-wider">Memory Access</label>
                <div className="flex items-center space-x-2 mt-2">
                  <input type="checkbox" id="mem" className="accent-primary w-4 h-4" defaultChecked />
                  <label htmlFor="mem" className="text-sm">Enable Vector DB Access</label>
                </div>
              </div>
            </CardContent>
          </Card>
        </aside>
      </main>
    </div>
  );
}
