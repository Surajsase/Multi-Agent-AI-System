"use client";

import React, { useEffect, useState, useRef } from 'react';
import { 
  Terminal, CheckCircle2, Rocket, Code2, ExternalLink, RefreshCw, 
  File, Folder, ChevronDown, ChevronRight, Save, Send, 
  Sparkles, MessageSquare, Code, Check, AlertCircle, FileCode2
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import Editor from "@monaco-editor/react";

interface Deployment {
  id: string;
  project_id: string;
  provider: string;
  frontend_url: string;
  backend_url: string;
  admin_url: string;
  repository_url: string;
  status: string;
  logs: string;
  created_at: string;
}

interface FileNode {
  name: string;
  path: string;
  is_dir: boolean;
  children?: FileNode[];
}

interface ChatMessage {
  sender: 'user' | 'assistant';
  text: string;
}

const getLanguageFromPath = (path: string) => {
  const ext = path.split('.').pop()?.toLowerCase();
  if (ext === 'py') return 'python';
  if (ext === 'js') return 'javascript';
  if (ext === 'ts') return 'typescript';
  if (ext === 'tsx') return 'typescript';
  if (ext === 'css') return 'css';
  if (ext === 'html') return 'html';
  if (ext === 'json') return 'json';
  if (ext === 'md') return 'markdown';
  if (ext === 'sql') return 'sql';
  return 'plaintext';
};

// Extract the first markdown code block from a text message
const extractCodeBlock = (text: string) => {
  const match = text.match(/```[a-zA-Z]*\n([\s\S]*?)```/);
  return match ? match[1] : null;
};

export function DeploymentDashboard({ projectId, token }: { projectId: string; token: string }) {
  const [deployments, setDeployments] = useState<Deployment[]>([]);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState<'dashboard' | 'workspace'>('dashboard');

  // Workspace explorer state
  const [files, setFiles] = useState<FileNode[]>([]);
  const [loadingFiles, setLoadingFiles] = useState(false);
  const [selectedFile, setSelectedFile] = useState<string>('');
  const [fileContent, setFileContent] = useState<string>('');
  const [loadingContent, setLoadingContent] = useState(false);
  const [expandedDirs, setExpandedDirs] = useState<Record<string, boolean>>({});
  
  // Save state
  const [saving, setSaving] = useState(false);
  const [saveStatus, setSaveStatus] = useState<'idle' | 'success' | 'error'>('idle');

  // Chat state
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  const fetchDeployments = async () => {
    try {
      const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/deployments`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setDeployments(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const fetchFiles = async () => {
    setLoadingFiles(true);
    try {
      const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/files`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setFiles(data.files || []);
      }
    } catch (e) {
      console.error("Error fetching workspace files:", e);
    } finally {
      setLoadingFiles(false);
    }
  };

  const loadFileContent = async (path: string) => {
    setLoadingContent(true);
    setSaveStatus('idle');
    try {
      const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/file?path=${encodeURIComponent(path)}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setFileContent(data.content);
        setSelectedFile(path);
      }
    } catch (e) {
      console.error("Error loading file content:", e);
    } finally {
      setLoadingContent(false);
    }
  };

  const saveFileContent = async () => {
    if (!selectedFile) return;
    setSaving(true);
    setSaveStatus('idle');
    try {
      const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/file`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}` 
        },
        body: JSON.stringify({ path: selectedFile, content: fileContent })
      });
      if (res.ok) {
        setSaveStatus('success');
        setTimeout(() => setSaveStatus('idle'), 3000);
      } else {
        setSaveStatus('error');
      }
    } catch (e) {
      console.error("Error saving file content:", e);
      setSaveStatus('error');
    } finally {
      setSaving(false);
    }
  };

  const sendChatMessage = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!chatInput.trim() || chatLoading) return;

    const userMsg = chatInput;
    setChatInput('');
    setChatMessages(prev => [...prev, { sender: 'user', text: userMsg }]);
    setChatLoading(true);

    try {
      const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          message: userMsg,
          open_file_path: selectedFile || null,
          open_file_content: selectedFile ? fileContent : null
        })
      });
      if (res.ok) {
        const data = await res.json();
        setChatMessages(prev => [...prev, { sender: 'assistant', text: data.response }]);
      } else {
        setChatMessages(prev => [...prev, { sender: 'assistant', text: "Sorry, I encountered an error communicating with the codebase helper agent." }]);
      }
    } catch (e) {
      console.error("Chat error:", e);
      setChatMessages(prev => [...prev, { sender: 'assistant', text: "Error: Could not connect to the codebase helper." }]);
    } finally {
      setChatLoading(false);
    }
  };

  const toggleDir = (path: string) => {
    setExpandedDirs(prev => ({
      ...prev,
      [path]: !prev[path]
    }));
  };

  // Scroll chat to bottom on new messages
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatMessages, chatLoading]);

  useEffect(() => {
    fetchDeployments();
  }, [projectId, token]);

  useEffect(() => {
    if (viewMode === 'workspace') {
      fetchFiles();
    }
  }, [viewMode]);

  // Recursive tree renderer helper
  const renderFileTree = (nodes: FileNode[]) => {
    return nodes.map((node) => {
      const isExpanded = expandedDirs[node.path];
      if (node.is_dir) {
        return (
          <div key={node.path} className="space-y-1">
            <button
              onClick={() => toggleDir(node.path)}
              className="flex items-center w-full gap-2 px-2 py-1.5 rounded text-sm text-muted-foreground hover:text-white hover:bg-white/5 transition-all text-left font-medium"
            >
              {isExpanded ? <ChevronDown className="w-4 h-4 shrink-0 text-muted-foreground/60" /> : <ChevronRight className="w-4 h-4 shrink-0 text-muted-foreground/60" />}
              <Folder className="w-4 h-4 text-amber-400 shrink-0 fill-amber-400/20" />
              <span className="truncate">{node.name}</span>
            </button>
            {isExpanded && node.children && (
              <div className="pl-4 border-l border-white/5 space-y-1 ml-2">
                {renderFileTree(node.children)}
              </div>
            )}
          </div>
        );
      }

      const isSelected = selectedFile === node.path;
      return (
        <button
          key={node.path}
          onClick={() => loadFileContent(node.path)}
          className={`flex items-center w-full gap-2 px-2 py-1.5 rounded text-sm transition-all text-left ${
            isSelected 
              ? 'bg-primary/10 text-primary border-l-2 border-primary font-medium' 
              : 'text-muted-foreground hover:text-white hover:bg-white/5'
          }`}
        >
          <File className="w-4 h-4 shrink-0 text-blue-400 fill-blue-400/10" />
          <span className="truncate">{node.name}</span>
        </button>
      );
    });
  };

  if (loading) {
    return <div className="p-8 text-center text-muted-foreground animate-pulse">Loading deployments...</div>;
  }

  if (deployments.length === 0) {
    return (
      <div className="p-12 text-center border border-dashed border-white/10 rounded-xl mt-4">
        <Rocket className="w-12 h-12 mx-auto text-muted-foreground mb-4 opacity-50" />
        <h3 className="text-xl font-semibold text-white mb-2">No Deployments Yet</h3>
        <p className="text-muted-foreground max-w-md mx-auto">
          Once the Orchestrator successfully completes the pipeline, your Local VS Code Workspace will appear here.
        </p>
      </div>
    );
  }

  const latest = deployments[0];

  return (
    <div className="space-y-6 mt-4 flex flex-col h-[calc(100vh-12rem)]">
      {/* Top Header Controls */}
      <div className="flex items-center justify-between border-b border-white/5 pb-4">
        <div className="flex items-center gap-4">
          <h2 className="text-2xl font-bold flex items-center gap-2 glow-text">
            <Terminal className="w-6 h-6 text-primary" /> Workspace Environment
          </h2>
          <div className="flex bg-[#0b0b12] rounded-lg p-1 border border-white/5">
            <button
              onClick={() => setViewMode('dashboard')}
              className={`px-4 py-1.5 rounded-md text-xs font-medium transition-all ${
                viewMode === 'dashboard' 
                  ? 'bg-primary/20 text-primary border border-primary/30 shadow-[0_0_10px_rgba(6,182,212,0.15)]' 
                  : 'text-muted-foreground hover:text-white'
              }`}
            >
              Dashboard View
            </button>
            <button
              onClick={() => setViewMode('workspace')}
              className={`px-4 py-1.5 rounded-md text-xs font-medium transition-all ${
                viewMode === 'workspace' 
                  ? 'bg-primary/20 text-primary border border-primary/30 shadow-[0_0_10px_rgba(6,182,212,0.15)]' 
                  : 'text-muted-foreground hover:text-white'
              }`}
            >
              Interactive Editor & Chat
            </button>
          </div>
        </div>
        <Button variant="outline" size="sm" onClick={fetchDeployments} className="gap-2 border-white/10 hover:bg-white/5 text-muted-foreground hover:text-white">
          <RefreshCw className="w-4 h-4" /> Refresh
        </Button>
      </div>

      {viewMode === 'dashboard' ? (
        /* --- Dashboard View --- */
        <div className="flex-1 overflow-y-auto space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="glass-panel p-6 rounded-xl border border-white/10 space-y-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-emerald-500/20 flex items-center justify-center text-emerald-400">
                  <CheckCircle2 className="w-5 h-5" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Status</p>
                  <p className="font-semibold text-emerald-400">Environment Ready</p>
                </div>
              </div>
              
              <div className="pt-4 border-t border-white/5 space-y-3">
                <div className="flex flex-col gap-1">
                  <span className="text-xs text-muted-foreground uppercase tracking-wider">Frontend URL</span>
                  <a href={latest.frontend_url} target="_blank" rel="noreferrer" className="flex items-center gap-2 text-primary hover:underline font-mono text-sm">
                    {latest.frontend_url} <ExternalLink className="w-3 h-3" />
                  </a>
                </div>
                <div className="flex flex-col gap-1">
                  <span className="text-xs text-muted-foreground uppercase tracking-wider">Backend URL</span>
                  <a href={latest.backend_url} target="_blank" rel="noreferrer" className="flex items-center gap-2 text-primary hover:underline font-mono text-sm">
                    {latest.backend_url} <ExternalLink className="w-3 h-3" />
                  </a>
                </div>
              </div>
            </div>

            <div className="glass-panel p-6 rounded-xl border border-white/10 space-y-4">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-full bg-blue-500/20 flex items-center justify-center text-blue-400">
                  <Code2 className="w-5 h-5" />
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Repository Path</p>
                  <p className="font-semibold text-blue-400">VS Code Ready</p>
                </div>
              </div>
              
              <div className="bg-[#0b0b12] rounded-lg p-4 font-mono text-xs text-muted-foreground overflow-x-auto border border-white/5">
                <span className="text-green-400">$&nbsp;</span> 
                {latest.repository_url?.replace('file://', '') || 'No path generated'}
              </div>

              <div className="text-xs text-muted-foreground mt-2 space-y-1">
                <p>1. Copy the path above.</p>
                <p>2. Open your terminal and run: <code className="text-white bg-white/10 px-1 py-0.5 rounded font-mono">code &lt;path&gt;</code></p>
              </div>
            </div>
          </div>

          <div className="glass-panel p-6 rounded-xl border border-white/10 flex-1 min-h-[200px] flex flex-col">
            <h3 className="text-sm font-semibold text-white mb-4 uppercase tracking-wider flex items-center gap-2">
              <Terminal className="w-4 h-4" /> Build Logs
            </h3>
            <div className="bg-[#0b0b12] rounded-lg p-4 font-mono text-xs text-muted-foreground flex-1 overflow-y-auto border border-white/5 whitespace-pre-wrap max-h-96">
              {latest.logs || "No logs available."}
            </div>
          </div>
        </div>
      ) : (
        /* --- Workspace View --- */
        <div className="flex-1 flex gap-6 overflow-hidden min-h-0">
          
          {/* File Explorer (Left) */}
          <div className="w-64 glass-panel border border-white/10 rounded-xl p-4 flex flex-col min-h-0 bg-[#09090f]/80 backdrop-blur-md">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-4 flex items-center gap-2">
              <Folder className="w-4 h-4 text-primary" /> Workspace Files
            </h3>
            {loadingFiles ? (
              <div className="flex-1 flex items-center justify-center text-muted-foreground text-xs animate-pulse">
                Scanning workspace...
              </div>
            ) : (
              <div className="flex-1 overflow-y-auto pr-1 space-y-1 scrollbar-thin">
                {files.length > 0 ? renderFileTree(files) : (
                  <div className="text-muted-foreground text-xs p-2">No files found. Try triggering a workflow run.</div>
                )}
              </div>
            )}
          </div>

          {/* Monaco Code Editor (Center) */}
          <div className="flex-1 glass-panel border border-white/10 rounded-xl flex flex-col min-h-0 overflow-hidden bg-[#09090f]/60">
            {selectedFile ? (
              <>
                <div className="flex items-center justify-between px-4 py-3 bg-[#0d0d14] border-b border-white/5">
                  <div className="flex items-center gap-2 font-mono text-xs text-muted-foreground truncate">
                    <FileCode2 className="w-4 h-4 text-primary shrink-0" />
                    <span className="truncate">{selectedFile}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    {saveStatus === 'success' && (
                      <span className="text-emerald-400 text-xs flex items-center gap-1">
                        <Check className="w-3.5 h-3.5" /> Saved successfully
                      </span>
                    )}
                    {saveStatus === 'error' && (
                      <span className="text-rose-400 text-xs flex items-center gap-1">
                        <AlertCircle className="w-3.5 h-3.5" /> Save failed
                      </span>
                    )}
                    <Button 
                      size="sm" 
                      onClick={saveFileContent} 
                      disabled={saving || loadingContent}
                      className="h-8 gap-2 bg-primary/20 text-primary hover:bg-primary/30 border border-primary/30"
                    >
                      <Save className="w-3.5 h-3.5" /> 
                      {saving ? "Saving..." : "Save Code"}
                    </Button>
                  </div>
                </div>
                <div className="flex-1 relative min-h-0">
                  {loadingContent ? (
                    <div className="absolute inset-0 bg-[#0d0d14]/80 backdrop-blur-sm z-10 flex items-center justify-center text-muted-foreground text-sm">
                      Loading file contents...
                    </div>
                  ) : null}
                  <Editor
                    height="100%"
                    language={getLanguageFromPath(selectedFile)}
                    theme="vs-dark"
                    value={fileContent}
                    onChange={(val) => setFileContent(val || "")}
                    options={{
                      fontSize: 13,
                      minimap: { enabled: false },
                      scrollBeyondLastLine: false,
                      wordWrap: "on",
                      fontFamily: "var(--font-mono, 'Courier New', Courier, monospace)",
                      cursorBlinking: "smooth",
                      padding: { top: 12, bottom: 12 }
                    }}
                  />
                </div>
              </>
            ) : (
              <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground p-8 text-center bg-[#0d0d14]/40">
                <Code className="w-12 h-12 text-primary/40 mb-3" />
                <h4 className="font-semibold text-white mb-1">No File Open</h4>
                <p className="text-xs max-w-xs">Select any file from the workspace tree on the left to start editing.</p>
              </div>
            )}
          </div>

          {/* Codebase Chat Assistant (Right) */}
          <div className="w-80 glass-panel border border-white/10 rounded-xl flex flex-col min-h-0 overflow-hidden bg-[#09090f]/80 backdrop-blur-md">
            <div className="px-4 py-3 border-b border-white/5 flex items-center gap-2 bg-[#0d0d14]">
              <Sparkles className="w-4 h-4 text-primary animate-pulse" />
              <h3 className="text-xs font-semibold uppercase tracking-wider text-white">Codebase Assistant</h3>
            </div>

            {/* Chat message stream */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4 scrollbar-thin">
              {chatMessages.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-center text-muted-foreground p-4">
                  <MessageSquare className="w-8 h-8 text-primary/40 mb-2" />
                  <p className="text-xs">Ask questions about this project's code or tell the assistant how to modify the open file.</p>
                </div>
              ) : (
                chatMessages.map((msg, i) => {
                  const parsedCode = extractCodeBlock(msg.text);
                  return (
                    <div key={i} className={`flex flex-col space-y-1 ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}>
                      <span className="text-[10px] text-muted-foreground font-medium uppercase tracking-wider">
                        {msg.sender === 'user' ? 'You' : 'Assistant'}
                      </span>
                      <div className={`p-3 rounded-lg text-xs max-w-[90%] whitespace-pre-wrap ${
                        msg.sender === 'user'
                          ? 'bg-primary/20 text-primary border border-primary/20'
                          : 'bg-[#0f0f18] text-white border border-white/5'
                      }`}>
                        {msg.text}
                        
                        {/* Apply code button if a code block is parsed in the AI response */}
                        {msg.sender === 'assistant' && parsedCode && selectedFile && (
                          <div className="mt-3 pt-2 border-t border-white/10 flex justify-end">
                            <Button
                              size="sm"
                              onClick={() => {
                                setFileContent(parsedCode);
                                setSaveStatus('idle');
                              }}
                              className="h-7 text-[10px] bg-primary/20 text-primary border border-primary/30 hover:bg-primary/30"
                            >
                              <Code className="w-3 h-3 mr-1" /> Insert Code to Editor
                            </Button>
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })
              )}

              {chatLoading && (
                <div className="flex flex-col space-y-1 items-start">
                  <span className="text-[10px] text-muted-foreground font-medium uppercase tracking-wider">Assistant</span>
                  <div className="bg-[#0f0f18] text-muted-foreground p-3 rounded-lg text-xs animate-pulse border border-white/5">
                    Analyzing codebase and writing response...
                  </div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Message input */}
            <form onSubmit={sendChatMessage} className="p-3 border-t border-white/5 bg-[#0d0d14] flex gap-2">
              <input
                type="text"
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                placeholder="Ask about codebase or propose a change..."
                disabled={chatLoading}
                className="flex-1 bg-[#09090f] text-xs text-white border border-white/10 rounded-lg px-3 py-2 outline-none focus:border-primary/50 transition-all"
              />
              <Button 
                type="submit" 
                size="icon" 
                disabled={!chatInput.trim() || chatLoading}
                className="h-8 w-8 bg-primary/20 text-primary border border-primary/30 hover:bg-primary/30 shrink-0"
              >
                <Send className="w-3.5 h-3.5" />
              </Button>
            </form>
          </div>

        </div>
      )}
    </div>
  );
}
