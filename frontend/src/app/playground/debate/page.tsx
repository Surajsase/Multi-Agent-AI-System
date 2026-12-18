"use client";

import { useState, useEffect } from "react";
import { useAuthStore } from "@/lib/store/auth";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Bot, MessageSquare, Play, Send, Zap, Save, Download, Printer } from "lucide-react";
import ReactMarkdown from 'react-markdown';
import { Badge } from "@/components/ui/badge";

const SYSTEM_AGENTS = [
  { id: 'sys-orchestrator', name: 'Orchestrator' },
  { id: 'sys-product-manager', name: 'Product Manager' },
  { id: 'sys-research', name: 'Research Agent' },
  { id: 'sys-analyst', name: 'Analyst Agent' },
  { id: 'sys-coder', name: 'Coder Agent' },
  { id: 'sys-security', name: 'Security Agent' },
  { id: 'sys-qa', name: 'QA Agent' },
  { id: 'sys-devops', name: 'Devops Agent' },
  { id: 'sys-ui', name: 'UI Agent' },
  { id: 'sys-software-architect', name: 'Software Architect' },
  { id: 'sys-web-surfer', name: 'Web Surfer' }
];

export default function DebateRoomPage() {
  const [topic, setTopic] = useState("");
  const [selectedAgents, setSelectedAgents] = useState<string[]>(['sys-software-architect', 'sys-security']);
  const [turns, setTurns] = useState(4);
  const [transcript, setTranscript] = useState<{ agent_name: string; message: string }[]>([]);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [agentsList, setAgentsList] = useState(SYSTEM_AGENTS);
  const { token } = useAuthStore();

  useEffect(() => {
    // Fetch user's custom agents
    const fetchAgents = async () => {
       let activeToken = token;
       if (!activeToken) {
         try {
           const stored = localStorage.getItem('nexus-auth-storage');
           if (stored) activeToken = JSON.parse(stored).state.token;
         } catch (e) {}
       }
       if (!activeToken) return;
       
       try {
         const pRes = await fetch("/api/v1/projects/", { headers: { Authorization: `Bearer ${activeToken}` }});
         if (!pRes.ok) return;
         const projects = await pRes.json();
         if (projects.length > 0) {
            const aRes = await fetch(`/api/v1/agents/project/${projects[0].id}`, { headers: { Authorization: `Bearer ${activeToken}` }});
            if (aRes.ok) {
               const customAgents = await aRes.json();
               const formatted = customAgents.map((a: any) => ({ id: a.id, name: `${a.name} (Custom)` }));
               setAgentsList([...SYSTEM_AGENTS, ...formatted]);
            }
         }
       } catch (e) {
         console.error("Error fetching custom agents:", e);
       }
    };
    fetchAgents();
  }, [token]);

  const toggleAgent = (id: string) => {
    setSelectedAgents(prev => 
      prev.includes(id) ? prev.filter(a => a !== id) : [...prev, id]
    );
  };

  const handleSave = async () => {
    setSaving(true);
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }
    
    try {
      const res = await fetch("/api/v1/agents/debates/save", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${activeToken}` },
        body: JSON.stringify({ topic, agent_ids: selectedAgents, transcript })
      });
      if (res.ok) {
        alert("Debate saved successfully to history!");
      } else {
        alert("Failed to save debate.");
      }
    } catch (e) {
      console.error(e);
      alert("Failed to save debate.");
    } finally {
      setSaving(false);
    }
  };

  const handleExportPDF = () => {
    window.print();
  };

  const startDebate = async () => {
    if (!topic.trim() || selectedAgents.length < 2) return;
    
    setLoading(true);
    setTranscript([]);

    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }

    try {
      const apiUrl = "/api/v1/agents/debate";

      const res = await fetch(apiUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Accept": "text/event-stream",
          Authorization: `Bearer ${activeToken}`
        },
        body: JSON.stringify({
          topic,
          agent_ids: selectedAgents,
          max_turns: turns
        })
      });

      if (!res.ok) {
        const errText = await res.text();
        throw new Error(`Failed to start debate: ${res.status} ${errText}`);
      }
      
      const reader = res.body?.getReader();
      if (!reader) throw new Error("No reader");
      
      const decoder = new TextDecoder("utf-8");
      let done = false;
      let currentTranscript: { agent_name: string; message: string }[] = [];
      let currentAgent = "";
      let currentMessage = "";
      let buffer = "";

      while (!done) {
        const { value, done: readerDone } = await reader.read();
        done = readerDone;
        if (value) {
          buffer += decoder.decode(value, { stream: true });
          let parts = buffer.split("\n\n");
          buffer = parts.pop() || "";
          
          for (const part of parts) {
            const lines = part.split("\n");
            let eventName = "";
            let dataStr = "";
            for (const line of lines) {
              if (line.startsWith("event: ")) eventName = line.slice(7).trim();
              if (line.startsWith("data: ")) dataStr = line.slice(6).trim();
            }
            if (eventName && dataStr) {
              try {
                const data = JSON.parse(dataStr);
                if (eventName === "agent_start") {
                  currentAgent = data.agent_name;
                  currentMessage = "";
                  currentTranscript.push({ agent_name: currentAgent, message: "" });
                  setTranscript([...currentTranscript]);
                } else if (eventName === "chunk") {
                  currentMessage += data.text;
                  currentTranscript[currentTranscript.length - 1].message = currentMessage;
                  setTranscript([...currentTranscript]);
                } else if (eventName === "error") {
                  console.error("Debate error:", data.error);
                  currentTranscript.push({ agent_name: "System Error", message: data.trace || data.error });
                  setTranscript([...currentTranscript]);
                }
              } catch (e) {
                // Ignore empty or invalid JSON
              }
            }
          }
        }
      }
    } catch (err: any) {
      console.error("Debate fetch error:", err);
      alert("Error starting debate: " + err.message);
      setTranscript([{ agent_name: "System", message: "Error running debate: " + err.message }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-8 h-full flex flex-col max-w-6xl mx-auto">
      <header className="flex justify-between items-start mb-8">
        <div>
          <h2 className="text-3xl font-bold flex items-center space-x-2">
            <MessageSquare className="text-primary w-8 h-8" />
            <span>Multi-Agent Debate Room</span>
          </h2>
          <p className="text-muted-foreground mt-1">Watch multiple autonomous agents debate a topic to reach the best conclusion.</p>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-[calc(100vh-12rem)]">
        {/* Left Column: Configuration */}
        <Card className="glass-panel border-white/10 flex flex-col col-span-1">
          <CardHeader>
            <CardTitle className="text-lg">Debate Settings</CardTitle>
          </CardHeader>
          <CardContent className="space-y-6 overflow-y-auto">
            <div className="space-y-2">
              <label className="text-sm font-medium">Topic or Problem</label>
              <Input 
                value={topic}
                onChange={e => setTopic(e.target.value)}
                placeholder="e.g. Design a new login system..."
                className="bg-black/40 border-white/10"
              />
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Number of Turns</label>
              <Input 
                type="number"
                min={2}
                max={10}
                value={turns}
                onChange={e => setTurns(parseInt(e.target.value) || 4)}
                className="bg-black/40 border-white/10 w-24"
              />
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium flex justify-between">
                <span>Select Participants</span>
                <span className="text-muted-foreground">{selectedAgents.length} selected</span>
              </label>
              <div className="flex flex-wrap gap-2 pt-2">
                {agentsList.map(agent => (
                  <Badge 
                    key={agent.id}
                    variant={selectedAgents.includes(agent.id) ? "default" : "outline"}
                    className={`cursor-pointer transition-all ${
                      selectedAgents.includes(agent.id) 
                        ? 'bg-primary text-primary-foreground' 
                        : 'hover:bg-white/10'
                    }`}
                    onClick={() => toggleAgent(agent.id)}
                  >
                    {agent.name}
                  </Badge>
                ))}
              </div>
              {selectedAgents.length < 2 && (
                <p className="text-xs text-amber-500 mt-2">Select at least 2 agents.</p>
              )}
            </div>

            <Button 
              onClick={startDebate} 
              disabled={loading || !topic.trim() || selectedAgents.length < 2}
              className="w-full bg-primary hover:bg-primary/80"
            >
              {loading ? (
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 border-2 border-white/20 border-t-white rounded-full animate-spin" />
                  <span>Agents are thinking...</span>
                </div>
              ) : (
                <div className="flex items-center space-x-2">
                  <Zap className="w-4 h-4" />
                  <span>Start Debate</span>
                </div>
              )}
            </Button>
          </CardContent>
        </Card>

        {/* Right Column: Transcript */}
        <Card id="printable-transcript" className="glass-panel border-white/10 col-span-2 flex flex-col print:absolute print:inset-0 print:border-none print:shadow-none print:bg-white print:text-black">
          <CardHeader className="border-b border-white/5 bg-white/5 print:bg-transparent print:border-b-black/20 flex flex-row items-center justify-between">
            <CardTitle className="text-lg flex items-center space-x-2 print:text-black">
              <Bot className="w-5 h-5" />
              <span>Live Transcript</span>
            </CardTitle>
            <div className="flex items-center space-x-2 print:hidden">
              <Button onClick={handleSave} disabled={saving || transcript.length === 0} variant="outline" size="sm" className="bg-black/20">
                <Save className="w-4 h-4 mr-2" />
                {saving ? "Saving..." : "Save"}
              </Button>
              <Button onClick={handleExportPDF} disabled={transcript.length === 0} variant="outline" size="sm" className="bg-black/20">
                <Printer className="w-4 h-4 mr-2" />
                Export PDF
              </Button>
            </div>
          </CardHeader>
          <CardContent className="flex-1 overflow-y-auto p-6 space-y-6">
            {transcript.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-muted-foreground space-y-4">
                {loading ? (
                  <>
                    <div className="w-12 h-12 border-4 border-primary/20 border-t-primary rounded-full animate-spin" />
                    <p>Generating debate... (this may take a minute)</p>
                  </>
                ) : (
                  <>
                    <MessageSquare className="w-12 h-12 opacity-20" />
                    <p>Enter a topic and start the debate to see the transcript here.</p>
                  </>
                )}
              </div>
            ) : (
              transcript.map((turn, i) => (
                <div key={i} className="flex flex-col space-y-2 animate-in fade-in slide-in-from-bottom-4 duration-500">
                  <div className="flex items-center space-x-2 print:text-black">
                    <div className="w-8 h-8 rounded bg-primary/20 print:bg-gray-200 flex items-center justify-center">
                      <Bot className="w-5 h-5 text-primary print:text-black" />
                    </div>
                    <span className="font-bold text-primary print:text-black">{turn.agent_name}</span>
                  </div>
                  <div className="bg-black/40 border border-white/5 print:bg-white print:border-gray-300 print:text-black rounded-2xl rounded-tl-sm p-4 text-sm text-foreground/90 leading-relaxed shadow-lg ml-10">
                    <div className="prose prose-invert print:prose-p:text-black print:prose-headings:text-black max-w-none">
                      <ReactMarkdown>
                        {turn.message}
                      </ReactMarkdown>
                    </div>
                  </div>
                </div>
              ))
            )}
          </CardContent>
        </Card>
      </div>
      
      {/* Global Print Styles */}
      <style dangerouslySetInnerHTML={{__html: `
        @media print {
          body > * { display: none !important; }
          #printable-transcript { display: flex !important; }
          .glass-panel { background: white !important; backdrop-filter: none !important; }
          * { color: black !important; }
        }
      `}} />
    </div>
  );
}
