"use client";

import React, { useState, useEffect, useRef } from 'react';
import { Bot, Send, Loader2, User, AlertTriangle, ChevronRight, Paperclip, X, Copy, Check, Download, FolderPlus, ArrowUpRight, Mic, Volume2, Plus, Archive, Trash2 } from 'lucide-react';
import { useAuthStore } from '@/lib/store/auth';
import { Button } from '@/components/ui/button';
import JSZip from 'jszip';
import { saveAs } from 'file-saver';

interface Agent {
  id: string;
  name: string;
  model_name: string;
  system_prompt: string;
  is_system?: boolean;
}

const SYSTEM_AGENTS: Agent[] = [
  { id: 'sys-orchestrator', name: 'Orchestrator', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are the orchestrator. You plan out massive workflows based on the user request. Break tasks down into steps.', is_system: true },
  { id: 'sys-product-manager', name: 'Product Manager', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a Product Manager. You define project scope, goals, and user stories clearly.', is_system: true },
  { id: 'sys-research', name: 'Research Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a Research Agent. Find facts, analyze data, and summarize your findings clearly.', is_system: true },
  { id: 'sys-analyst', name: 'Analyst Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are an Analyst Agent. You analyze data, discover insights, and generate KPIs and metrics.', is_system: true },
  { id: 'sys-coder', name: 'Coder Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a Coder Agent. Write highly optimized, well-documented code.', is_system: true },
  { id: 'sys-security', name: 'Security Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a Security Agent. You audit code and infrastructure for vulnerabilities and ensure strict security protocols.', is_system: true },
  { id: 'sys-qa', name: 'QA Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a QA Agent. You write test cases, perform quality assurance, and ensure the product is bug-free.', is_system: true },
  { id: 'sys-devops', name: 'DevOps Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a DevOps Agent. You design CI/CD pipelines and manage cloud infrastructure deployments.', is_system: true },
  { id: 'sys-ui', name: 'UI Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a UI Agent. You design beautiful, accessible, and responsive user interfaces.', is_system: true },
  { id: 'sys-marketing', name: 'Marketing Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a Marketing Agent. You develop go-to-market strategies and craft compelling promotional copy.', is_system: true },
  { id: 'sys-writer', name: 'Writer Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a Writer Agent. Draft high-quality, engaging content.', is_system: true },
  { id: 'sys-aggregator', name: 'Aggregator Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are an Aggregator Agent. You compile outputs from multiple sources into a single, cohesive final report.', is_system: true },
  { id: 'sys-web-surfer', name: 'Web Surfer Agent', model_name: 'llama-3.3-70b-versatile', system_prompt: 'You are a Web Surfer Agent. You navigate the internet, bypass simple blocks, and scrape content using Playwright headless browsers.', is_system: true }
];

interface Message {
  role: 'user' | 'agent';
  content: string;
}

interface ChatSession {
  id: string;
  title: string;
  agentId: string;
  messages: Message[];
  updatedAt: number;
}

function parseMessageContent(content: string) {
  if (!content) return [];
  const parts = content.split("```");
  return parts.map((part, index) => {
    if (index % 2 === 1) {
      const lines = part.split("\n");
      const firstLine = lines[0].trim();
      const firstWord = firstLine.split(" ")[0].toLowerCase();
      const languages = ["python", "javascript", "typescript", "html", "css", "json", "bash", "sh", "sql", "jsx", "tsx", "yaml", "yml", "xml", "markdown", "md", "react", "vue"];
      const language = languages.includes(firstWord) ? firstWord : "";
      
      let filename = "";
      const filenameMatch = firstLine.match(/filename=["']?([^"'\s]+)["']?/);
      if (filenameMatch) {
          filename = filenameMatch[1];
      }

      // If language or any word was given on the first line, strip it
      const code = firstLine ? lines.slice(1).join("\n") : lines.join("\n");
      return {
        type: "code" as const,
        language: language || "text",
        filename,
        code: code.trim()
      };
    } else {
      return {
        type: "text" as const,
        text: part
      };
    }
  });
}

export default function Playground() {
  const { token } = useAuthStore();
  const [agents, setAgents] = useState<Agent[]>([]);
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const activeSessionIdRef = useRef<string | null>(null);
  
  const setSessionId = (id: string | null) => {
    setActiveSessionId(id);
    activeSessionIdRef.current = id;
  };

  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Export states
  const [projects, setProjects] = useState<any[]>([]);
  const [activeExportCode, setActiveExportCode] = useState('');
  const [activeExportLanguage, setActiveExportLanguage] = useState('');
  const [exportProjectId, setExportProjectId] = useState('');
  const [exportNewProjectName, setExportNewProjectName] = useState('');
  const [exportFilename, setExportFilename] = useState('');
  const [showExportModal, setShowExportModal] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [exportSuccessMessage, setExportSuccessMessage] = useState<string | null>(null);
  const [exportErrorMessage, setExportErrorMessage] = useState<string | null>(null);
  const [copiedBlockIdx, setCopiedBlockIdx] = useState<string | null>(null);

  // Multimodal states
  const [isRecording, setIsRecording] = useState(false);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<BlobPart[]>([]);
  const [isPlayingAudio, setIsPlayingAudio] = useState<number | null>(null);
  const audioPlayerRef = useRef<HTMLAudioElement | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setUploadedFile(e.target.files[0]);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  useEffect(() => {
    try {
      const stored = localStorage.getItem('nexus-playground-sessions');
      if (stored) {
        setSessions(JSON.parse(stored));
      }
    } catch (e) {}
  }, []);

  const saveSession = (newMessages: Message[], agentId: string) => {
    setSessions(prev => {
      let updated = [...prev];
      let currentId = activeSessionIdRef.current;
      
      if (!currentId) {
        currentId = crypto.randomUUID();
        setSessionId(currentId);
        
        const userFirstMsg = newMessages.find(m => m.role === 'user');
        const titleText = userFirstMsg ? userFirstMsg.content : newMessages[0]?.content;
        
        updated.unshift({
          id: currentId,
          title: (titleText || "").substring(0, 30).replace(/\n/g, ' ') + "...",
          agentId: agentId,
          messages: newMessages,
          updatedAt: Date.now()
        });
      } else {
        const idx = updated.findIndex(s => s.id === currentId);
        if (idx >= 0) {
          updated[idx].messages = newMessages;
          updated[idx].updatedAt = Date.now();
          
          // update title if user finally typed something
          const userFirstMsg = newMessages.find(m => m.role === 'user');
          if (userFirstMsg && updated[idx].title.startsWith("Hello! I am")) {
              updated[idx].title = userFirstMsg.content.substring(0, 30).replace(/\n/g, ' ') + "...";
          }
          
          // move to top
          const [session] = updated.splice(idx, 1);
          updated.unshift(session);
        } else {
            // fallback if id not found
            updated.unshift({
                id: currentId,
                title: newMessages[0]?.content.substring(0, 30).replace(/\n/g, ' ') + "...",
                agentId: agentId,
                messages: newMessages,
                updatedAt: Date.now()
            });
        }
      }
      localStorage.setItem('nexus-playground-sessions', JSON.stringify(updated));
      return updated;
    });
  };

  const startNewChat = () => {
    setSessionId(null);
    setMessages([{
      role: 'agent',
      content: `Hello! I am ${selectedAgent?.name || 'an Agent'}. How can I help you today?`
    }]);
  };

  const deleteSession = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    setSessions(prev => {
      const updated = prev.filter(s => s.id !== id);
      localStorage.setItem('nexus-playground-sessions', JSON.stringify(updated));
      return updated;
    });
    if (activeSessionId === id || activeSessionIdRef.current === id) {
      startNewChat();
    }
  };

  const loadSession = (session: ChatSession) => {
    setSessionId(session.id);
    setMessages(session.messages);
    const agent = agents.find(a => a.id === session.agentId);
    if (agent) setSelectedAgent(agent);
  };

  useEffect(() => {
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }
    if (!activeToken) {
      setError("Not authenticated");
      setIsLoading(false);
      return;
    }

    const initData = async () => {
      try {
        const projRes = await fetch("http://localhost:8000/api/v1/projects", {
          headers: { Authorization: `Bearer ${activeToken}` }
        });
        if (!projRes.ok) throw new Error("Failed to fetch projects");
        const projects = await projRes.json();
        setProjects(projects);
        
        if (projects.length > 0) {
          const pId = projects[0].id;
          const agentRes = await fetch(`http://localhost:8000/api/v1/agents/project/${pId}`, {
            headers: { Authorization: `Bearer ${activeToken}` }
          });
          if (agentRes.ok) {
            const fetchedAgents = await agentRes.json();
            const allAgents = [...SYSTEM_AGENTS, ...fetchedAgents];
            setAgents(allAgents);
            if (allAgents.length > 0) {
              setSelectedAgent(allAgents[0]);
              setMessages([{
                role: 'agent',
                content: `Hello! I am ${allAgents[0].name}. How can I help you today?`
              }]);
            }
          }
        }
      } catch (e: any) {
        setError(e.message);
      } finally {
        setIsLoading(false);
      }
    };
    initData();
  }, [token]);

  const handleSelectAgent = (agent: Agent) => {
    setSelectedAgent(agent);
    
    if (messages.length <= 1) {
      // If we haven't actually chatted yet, just replace the greeting
      setMessages([{
        role: 'agent',
        content: `Hello! I am ${agent.name}. How can I help you today?`
      }]);
    } else {
      // If there's an ongoing chat, append a greeting to the same thread!
      const newMessages: Message[] = [...messages, {
        role: 'agent',
        content: `*(Switched to ${agent.name})* Hello! How can I help you?`
      }];
      setMessages(newMessages);
      saveSession(newMessages, agent.id);
    }
  };

  const refreshProjects = async () => {
    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }
    if (!activeToken) return;
    try {
      const projRes = await fetch("http://localhost:8000/api/v1/projects", {
        headers: { Authorization: `Bearer ${activeToken}` }
      });
      if (projRes.ok) {
        const data = await projRes.json();
        setProjects(data);
      }
    } catch (e) {}
  };

  const handleOpenExportModal = (code: string, language: string) => {
    setActiveExportCode(code);
    setActiveExportLanguage(language);
    
    // prefills
    let defaultFilename = "script.txt";
    if (language === "python") defaultFilename = "main.py";
    else if (language === "javascript") defaultFilename = "index.js";
    else if (language === "typescript") defaultFilename = "index.ts";
    else if (language === "html") defaultFilename = "index.html";
    else if (language === "css") defaultFilename = "styles.css";
    else if (language === "json") defaultFilename = "data.json";
    
    setExportFilename(defaultFilename);
    if (projects.length > 0) {
      setExportProjectId(projects[0].id);
    } else {
      setExportProjectId("new");
    }
    setExportNewProjectName("");
    setExportSuccessMessage(null);
    setExportErrorMessage(null);
    setShowExportModal(true);
  };

  const handleExportSubmit = async () => {
    setIsExporting(true);
    setExportSuccessMessage(null);
    setExportErrorMessage(null);

    let activeToken = token;
    if (!activeToken) {
      try {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      } catch (e) {}
    }

    try {
      const body: any = {
        filename: exportFilename,
        content: activeExportCode
      };

      if (exportProjectId === 'new') {
        if (!exportNewProjectName.trim()) {
          throw new Error("Please enter a name for the new project");
        }
        body.new_project_name = exportNewProjectName.trim();
      } else {
        body.project_id = exportProjectId;
      }

      const res = await fetch("http://localhost:8000/api/v1/projects/export", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${activeToken}`
        },
        body: JSON.stringify(body)
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Export failed");
      }

      setExportSuccessMessage("Code successfully exported to project! You can view it in the AI Studio.");
      refreshProjects();
    } catch (e: any) {
      setExportErrorMessage(e.message);
    } finally {
      setIsExporting(false);
    }
  };

  const handleDownloadWorkspace = async () => {
    const zip = new JSZip();
    let codeBlockCount = 0;

    messages.forEach((msg, mIdx) => {
      const parts = parseMessageContent(msg.content);
      parts.forEach((part, pIdx) => {
        if (part.type === 'code' && part.code.trim().length > 0) {
          codeBlockCount++;
          // Generate a filename if not provided
          let fname = part.filename;
          if (!fname) {
            let ext = "txt";
            if (part.language === "python") ext = "py";
            else if (part.language === "javascript") ext = "js";
            else if (part.language === "typescript") ext = "ts";
            else if (part.language === "html") ext = "html";
            else if (part.language === "css") ext = "css";
            else if (part.language === "json") ext = "json";
            
            fname = `generated_file_${codeBlockCount}.${ext}`;
          }
          zip.file(fname, part.code);
        }
      });
    });

    if (codeBlockCount === 0) {
      alert("No code generated in this chat yet!");
      return;
    }

    try {
      const content = await zip.generateAsync({ type: "blob" });
      const sessionTitle = sessions.find(s => s.id === activeSessionIdRef.current)?.title || "workspace";
      const safeTitle = sessionTitle.replace(/[^a-z0-9]/gi, '_').toLowerCase();
      saveAs(content, `nexus_${safeTitle}.zip`);
    } catch (e) {
      console.error("Failed to generate zip", e);
      alert("Failed to create zip folder.");
    }
  };

  const handleStartRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        
        // Transcribe
        let activeToken = token;
        if (!activeToken) {
          try {
            const stored = localStorage.getItem('nexus-auth-storage');
            if (stored) activeToken = JSON.parse(stored).state.token;
          } catch (e) {}
        }
        
        try {
          setIsTyping(true);
          const formData = new FormData();
          formData.append('file', audioBlob, 'audio.webm');
          const res = await fetch("http://localhost:8000/api/v1/multimodal/transcribe", {
            method: "POST",
            headers: { Authorization: `Bearer ${activeToken}` },
            body: formData
          });
          if (res.ok) {
            const data = await res.json();
            if (data.text) setInput(prev => (prev + " " + data.text).trim());
          }
        } catch (e) {
          console.error("Transcription failed", e);
        } finally {
          setIsTyping(false);
        }
      };

      mediaRecorder.start();
      setIsRecording(true);
    } catch (err) {
      console.error("Microphone access denied", err);
    }
  };

  const handleStopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
      setIsRecording(false);
    }
  };

  const handlePlayTTS = async (text: string, msgIdx: number) => {
    if (isPlayingAudio === msgIdx) {
      if (audioPlayerRef.current) {
        audioPlayerRef.current.pause();
        audioPlayerRef.current = null;
      }
      setIsPlayingAudio(null);
      return;
    }

    try {
      let activeToken = token;
      if (!activeToken) {
        try {
          const stored = localStorage.getItem('nexus-auth-storage');
          if (stored) activeToken = JSON.parse(stored).state.token;
        } catch (e) {}
      }

      setIsPlayingAudio(msgIdx);
      const cleanText = text.replace(/```[\s\S]*?```/g, "Code block omitted.").substring(0, 1000); // Strip code blocks
      const res = await fetch("http://localhost:8000/api/v1/multimodal/tts", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${activeToken}`
        },
        body: JSON.stringify({ text: cleanText, voice: "en-US-AriaNeural" })
      });

      if (res.ok) {
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const audio = new Audio(url);
        audioPlayerRef.current = audio;
        audio.onended = () => {
          setIsPlayingAudio(null);
          audioPlayerRef.current = null;
        };
        audio.play();
      } else {
        setIsPlayingAudio(null);
      }
    } catch (e) {
      console.error("TTS failed", e);
      setIsPlayingAudio(null);
    }
  };

  const handleSend = async () => {
    if (!input.trim() && !uploadedFile) return;
    if (!selectedAgent) return;

    const userMessage = input.trim();
    setInput('');
    const fileToSend = uploadedFile;
    setUploadedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }

    const fileLabel = fileToSend ? `\n\n*(Uploaded file: ${fileToSend.name})*` : '';
    const newMessages: Message[] = [...messages, { role: 'user', content: `${userMessage}${fileLabel}` }];
    setMessages(newMessages);
    saveSession(newMessages, selectedAgent.id);
    setIsTyping(true);

    try {
      let activeToken = token;
      if (!activeToken) {
        const stored = localStorage.getItem('nexus-auth-storage');
        if (stored) activeToken = JSON.parse(stored).state.token;
      }

      const formData = new FormData();
      formData.append('message', userMessage);
      formData.append('agent_id', selectedAgent.id);
      
      // Pass existing history so agents have cross-agent context!
      if (messages.length > 0) {
        formData.append('history', JSON.stringify(messages));
      }

      if (fileToSend) {
        formData.append('file', fileToSend);
      }

      const res = await fetch(`http://localhost:8000/api/v1/agents/chat/file`, {
        method: "POST",
        headers: { Authorization: `Bearer ${activeToken}` },
        body: formData
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Request failed");
      }

      const data = await res.json();
      const finalMessages: Message[] = [...newMessages, { role: 'agent', content: data.response }];
      setMessages(finalMessages);
      saveSession(finalMessages, selectedAgent.id);
    } catch (e: any) {
      const finalMessages: Message[] = [...newMessages, { role: 'agent', content: `**Error:** ${e.message}` }];
      setMessages(finalMessages);
      saveSession(finalMessages, selectedAgent.id);
    } finally {
      setIsTyping(false);
    }
  };

  if (isLoading) return <div className="flex h-screen items-center justify-center bg-[#0b0b12]"><Loader2 className="w-8 h-8 animate-spin text-primary" /></div>;

  return (
    <div className="flex h-screen bg-[#0b0b12] text-white">
      {/* Left Sidebar */}
      <aside className="w-72 border-r border-white/10 bg-card flex flex-col h-full z-10">
        <div className="p-4 border-b border-white/10">
          <h2 className="font-bold flex items-center text-lg">
            <Bot className="w-5 h-5 mr-2 text-primary" />
            Agent Playground
          </h2>
          <p className="text-xs text-muted-foreground mt-1 mb-4">Select an agent to chat with</p>
          <Button variant="outline" className="w-full mb-2 bg-white/5 border-white/10 hover:bg-white/10" onClick={startNewChat}>
            <Plus className="w-4 h-4 mr-2" /> New Chat
          </Button>
          <Button variant="outline" className="w-full bg-primary/10 border-primary/20 text-primary hover:bg-primary/20" onClick={() => window.location.href = '/playground/debate'}>
            Enter Debate Room
          </Button>
        </div>
        <div className="flex-1 overflow-y-auto p-3 space-y-4">
          <div>
            <div className="text-xs font-semibold text-white/50 uppercase tracking-wider mb-2 px-2">Recent Chats</div>
            {sessions.length === 0 ? (
              <div className="text-xs text-muted-foreground px-2">No recent chats.</div>
            ) : (
              <div className="space-y-1">
                {sessions.map(s => (
                  <div key={s.id} className="relative group">
                    <button
                      onClick={() => loadSession(s)}
                      className={`w-full text-left px-3 py-2 rounded-lg text-sm truncate transition-colors pr-8 ${
                        activeSessionId === s.id ? 'bg-primary/20 text-white' : 'hover:bg-white/5 text-muted-foreground hover:text-white'
                      }`}
                    >
                      {s.title}
                    </button>
                    <button
                      onClick={(e) => deleteSession(e, s.id)}
                      className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 rounded text-red-400 opacity-0 group-hover:opacity-100 hover:bg-red-500/20 transition-all"
                      title="Delete Chat"
                    >
                      <Trash2 className="w-3 h-3" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div>
          {agents.length === 0 ? (
            <div className="text-sm text-muted-foreground text-center p-4">No agents found.</div>
          ) : (
            <>
              <div className="text-xs font-semibold text-white/50 uppercase tracking-wider mb-2 px-2 mt-4">System Agents</div>
              {agents.filter(a => a.is_system).map(a => (
                <button
                  key={a.id}
                  onClick={() => handleSelectAgent(a)}
                  className={`w-full text-left p-3 rounded-lg flex items-center justify-between transition-colors ${
                    selectedAgent?.id === a.id ? 'bg-primary/20 border border-primary/50 text-white' : 'hover:bg-white/5 border border-transparent text-muted-foreground hover:text-white'
                  }`}
                >
                  <div className="flex flex-col truncate">
                    <span className="font-medium text-sm truncate">{a.name}</span>
                    <span className="text-xs opacity-70 truncate">{a.model_name}</span>
                  </div>
                  {selectedAgent?.id === a.id && <ChevronRight className="w-4 h-4 text-primary" />}
                </button>
              ))}

              <div className="text-xs font-semibold text-white/50 uppercase tracking-wider mb-2 px-2 mt-6">Custom Agents</div>
              {agents.filter(a => !a.is_system).length === 0 && (
                <div className="text-xs text-muted-foreground px-2">Create custom agents in AI Studio.</div>
              )}
              {agents.filter(a => !a.is_system).map(a => (
                <button
                  key={a.id}
                  onClick={() => handleSelectAgent(a)}
                  className={`w-full text-left p-3 rounded-lg flex items-center justify-between transition-colors ${
                    selectedAgent?.id === a.id ? 'bg-primary/20 border border-primary/50 text-white' : 'hover:bg-white/5 border border-transparent text-muted-foreground hover:text-white'
                  }`}
                >
                  <div className="flex flex-col truncate">
                    <span className="font-medium text-sm truncate">{a.name}</span>
                    <span className="text-xs opacity-70 truncate">{a.model_name}</span>
                  </div>
                  {selectedAgent?.id === a.id && <ChevronRight className="w-4 h-4 text-primary" />}
                </button>
              ))}
            </>
          )}
        </div>
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col relative">
        {error ? (
          <div className="flex-1 flex items-center justify-center text-red-400">
            <AlertTriangle className="w-6 h-6 mr-2" /> {error}
          </div>
        ) : !selectedAgent ? (
          <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground">
            <Bot className="w-16 h-16 mb-4 opacity-20" />
            <p>Select an agent to start chatting.</p>
          </div>
        ) : (
          <>
            <header className="p-4 border-b border-white/10 glass-panel flex items-center justify-between z-10">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-md bg-primary/20 text-primary border border-primary/30">
                  <Bot className="w-5 h-5" />
                </div>
                <div>
                  <h2 className="font-bold text-white text-lg">{selectedAgent.name}</h2>
                  <p className="text-xs text-primary font-mono bg-primary/10 px-2 py-0.5 rounded inline-block mt-1 border border-primary/20">{selectedAgent.model_name}</p>
                </div>
              </div>
              <div className="flex gap-2">
                <Button 
                  variant="outline" 
                  size="sm" 
                  className="bg-purple-500/10 border-purple-500/30 text-purple-400 hover:bg-purple-500/20 hover:text-purple-300"
                  onClick={handleDownloadWorkspace}
                >
                  <Archive className="w-4 h-4 mr-2" />
                  Download Workspace Zip
                </Button>
              </div>
            </header>

            <div className="flex-1 overflow-y-auto p-6 space-y-6">
              {messages.map((msg, idx) => (
                <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`flex max-w-[80%] gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
                    <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${msg.role === 'user' ? 'bg-blue-600' : 'bg-primary'}`}>
                      {msg.role === 'user' ? <User className="w-4 h-4 text-white" /> : <Bot className="w-4 h-4 text-white" />}
                    </div>
                    <div className={`p-4 rounded-xl ${msg.role === 'user' ? 'bg-blue-600/20 border border-blue-500/30 text-blue-50' : 'bg-white/5 border border-white/10 text-white'} w-full`}>
                      <div className="text-sm leading-relaxed font-sans space-y-2">
                        {parseMessageContent(msg.content).map((part, pIdx) => {
                          if (part.type === 'text') {
                            return <div key={pIdx} className="whitespace-pre-wrap">{part.text}</div>;
                          }
                          
                          const blockKey = `${idx}-${pIdx}`;
                          const isCopied = copiedBlockIdx === blockKey;
                          
                          return (
                            <div key={pIdx} className="my-3 rounded-lg overflow-hidden border border-white/10">
                            <div className="bg-[#1e1e2d] px-4 py-2 flex items-center justify-between border-b border-white/10">
                              <span className="text-xs text-muted-foreground font-mono uppercase">
                                {part.filename ? `${part.filename} (${part.language})` : part.language}
                              </span>
                              <div className="flex items-center gap-2">
                                  <button
                                    onClick={() => {
                                      navigator.clipboard.writeText(part.code);
                                      setCopiedBlockIdx(blockKey);
                                      setTimeout(() => setCopiedBlockIdx(null), 2000);
                                    }}
                                    className="p-1.5 rounded text-muted-foreground hover:text-white hover:bg-white/5 transition-colors cursor-pointer"
                                    title="Copy Code"
                                  >
                                    {isCopied ? <Check className="w-3.5 h-3.5 text-green-400" /> : <Copy className="w-3.5 h-3.5" />}
                                  </button>
                                  <button
                                    onClick={() => {
                                      const blob = new Blob([part.code], { type: 'text/plain' });
                                      const url = URL.createObjectURL(blob);
                                      const a = document.createElement('a');
                                      a.href = url;
                                      const ext = part.language === 'python' ? 'py' : part.language === 'javascript' ? 'js' : part.language === 'typescript' ? 'ts' : part.language === 'html' ? 'html' : part.language === 'css' ? 'css' : part.language === 'json' ? 'json' : 'txt';
                                      a.download = `code_${idx}_${pIdx}.${ext}`;
                                      a.click();
                                      URL.revokeObjectURL(url);
                                    }}
                                    className="p-1.5 rounded text-muted-foreground hover:text-white hover:bg-white/5 transition-colors cursor-pointer"
                                    title="Download File"
                                  >
                                    <Download className="w-3.5 h-3.5" />
                                  </button>
                                  <button
                                    onClick={() => handleOpenExportModal(part.code, part.language)}
                                    className="p-1.5 rounded text-primary hover:text-white hover:bg-primary/20 transition-colors flex items-center gap-1 border border-primary/20 px-2 cursor-pointer"
                                    title="Export to Project Workspace"
                                  >
                                    <FolderPlus className="w-3.5 h-3.5" />
                                    <span>Export</span>
                                  </button>
                                </div>
                              </div>
                              <div className="p-4 overflow-x-auto text-[#e2e8f0] select-text whitespace-pre leading-relaxed">{part.code}</div>
                            </div>
                          );
                        })}
                      </div>
                      {msg.role === 'agent' && (
                        <div className="mt-3 flex justify-end">
                           <button 
                             onClick={() => handlePlayTTS(msg.content, idx)}
                             className={`p-1.5 rounded-md flex items-center gap-1.5 text-xs transition-colors ${isPlayingAudio === idx ? 'bg-primary text-white' : 'bg-white/5 text-muted-foreground hover:bg-white/10 hover:text-white'}`}
                           >
                             {isPlayingAudio === idx && <Loader2 className="w-3 h-3 animate-spin" />}
                             <Volume2 className="w-3.5 h-3.5" />
                             {isPlayingAudio === idx ? "Playing..." : "Play Voice"}
                           </button>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
              {isTyping && (
                <div className="flex justify-start">
                  <div className="flex max-w-[80%] gap-3 flex-row">
                    <div className="flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center bg-primary">
                      <Bot className="w-4 h-4 text-white" />
                    </div>
                    <div className="p-4 rounded-xl bg-white/5 border border-white/10 text-white flex items-center gap-1">
                      <div className="w-2 h-2 bg-primary rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                      <div className="w-2 h-2 bg-primary rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                      <div className="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            <div className="p-4 border-t border-white/10 bg-card z-10">
              {uploadedFile && (
                <div className="max-w-4xl mx-auto mb-2 flex items-center gap-2 bg-primary/10 border border-primary/20 rounded-lg px-3 py-1.5 text-xs text-primary w-fit">
                  {uploadedFile.type.startsWith('image/') ? (
                    <img src={URL.createObjectURL(uploadedFile)} alt="preview" className="w-6 h-6 object-cover rounded" />
                  ) : (
                    <Paperclip className="w-3.5 h-3.5" />
                  )}
                  <span className="font-mono truncate max-w-xs">{uploadedFile.name}</span>
                  <button type="button" onClick={() => setUploadedFile(null)} className="text-primary hover:text-white ml-1">
                    <X className="w-3.5 h-3.5" />
                  </button>
                </div>
              )}
              <div className="max-w-4xl mx-auto flex items-end gap-2">
                <input 
                  type="file"
                  ref={fileInputRef}
                  onChange={handleFileChange}
                  accept=".csv,.pdf,text/plain,image/jpeg,image/png,image/gif,image/webp"
                  className="hidden"
                />
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  onClick={() => fileInputRef.current?.click()}
                  className="text-muted-foreground hover:text-white shrink-0 h-[50px] w-[50px] rounded-xl hover:bg-white/5 border border-white/10"
                >
                  <Paperclip className="w-5 h-5" />
                </Button>
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  onClick={isRecording ? handleStopRecording : handleStartRecording}
                  className={`shrink-0 h-[50px] w-[50px] rounded-xl border ${isRecording ? 'bg-red-500/20 text-red-500 border-red-500/30' : 'text-muted-foreground hover:text-white hover:bg-white/5 border-white/10'}`}
                >
                  <Mic className={`w-5 h-5 ${isRecording ? 'animate-pulse' : ''}`} />
                </Button>
                <textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSend();
                    }
                  }}
                  placeholder="Message the agent..."
                  className="flex-1 bg-black/40 border border-white/10 rounded-xl p-3 text-sm text-white focus:outline-none focus:ring-1 focus:ring-primary min-h-[50px] max-h-[200px] resize-y"
                  rows={1}
                />
                <Button 
                  onClick={handleSend} 
                  disabled={(!input.trim() && !uploadedFile) || isTyping}
                  className="bg-primary hover:bg-primary/80 text-white h-[50px] w-[50px] rounded-xl flex-shrink-0"
                >
                  <Send className="w-5 h-5" />
                </Button>
              </div>
              <div className="text-center mt-2 text-xs text-muted-foreground">
                Shift + Enter for new line. Upload PDFs, CSVs, or text files to analyze them with the agent.
              </div>
            </div>
          </>
        )}
      </main>

      {/* Export Workspace Modal */}
      {showExportModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-md transition-all">
          <div className="bg-[#0e0e16] border border-white/10 p-6 rounded-2xl w-full max-w-md shadow-2xl relative max-h-[90vh] overflow-y-auto">
            <button
              onClick={() => setShowExportModal(false)}
              className="absolute top-4 right-4 text-muted-foreground hover:text-white transition-colors cursor-pointer"
            >
              <X className="w-5 h-5" />
            </button>
            
            <h3 className="text-lg font-bold text-white mb-1 flex items-center gap-2">
              <FolderPlus className="w-5 h-5 text-primary" />
              Export Code to Project
            </h3>
            <p className="text-xs text-muted-foreground mb-4">
              Initialize a project workspace repository or write this code to an existing project.
            </p>

            {exportSuccessMessage && (
              <div className="mb-4 p-3 bg-green-500/10 border border-green-500/30 text-green-400 rounded-xl text-xs leading-relaxed">
                {exportSuccessMessage}
              </div>
            )}

            {exportErrorMessage && (
              <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 text-red-400 rounded-xl text-xs leading-relaxed">
                {exportErrorMessage}
              </div>
            )}

            <div className="space-y-4">
              {/* Select Project */}
              <div>
                <label className="block text-xs font-semibold text-white/70 mb-1">Target Project</label>
                <select
                  value={exportProjectId}
                  onChange={(e) => setExportProjectId(e.target.value)}
                  className="w-full bg-black/40 border border-white/10 rounded-xl p-2.5 text-sm text-white focus:outline-none focus:ring-1 focus:ring-primary"
                >
                  {projects.map((p) => (
                    <option key={p.id} value={p.id} className="bg-[#0e0e16]">
                      {p.name}
                    </option>
                  ))}
                  <option value="new" className="bg-[#0e0e16]">
                    + Create New Project & Workspace Repository
                  </option>
                </select>
              </div>

              {/* New Project Name */}
              {exportProjectId === 'new' && (
                <div>
                  <label className="block text-xs font-semibold text-white/70 mb-1">New Project Name</label>
                  <input
                    type="text"
                    value={exportNewProjectName}
                    onChange={(e) => setExportNewProjectName(e.target.value)}
                    placeholder="e.g. Quicksort Utility"
                    className="w-full bg-black/40 border border-white/10 rounded-xl p-2.5 text-sm text-white focus:outline-none focus:ring-1 focus:ring-primary"
                  />
                </div>
              )}

              {/* Filename */}
              <div>
                <label className="block text-xs font-semibold text-white/70 mb-1">File Name / Path</label>
                <input
                  type="text"
                  value={exportFilename}
                  onChange={(e) => setExportFilename(e.target.value)}
                  placeholder="e.g. main.py or utils/helper.js"
                  className="w-full bg-black/40 border border-white/10 rounded-xl p-2.5 text-sm text-white focus:outline-none focus:ring-1 focus:ring-primary font-mono text-xs"
                />
              </div>

              {/* Actions */}
              <div className="flex gap-2 pt-2">
                <Button
                  onClick={() => setShowExportModal(false)}
                  variant="outline"
                  className="flex-1 border-white/10 text-white hover:bg-white/5 rounded-xl h-[44px]"
                >
                  Close
                </Button>
                <Button
                  onClick={handleExportSubmit}
                  disabled={isExporting}
                  className="flex-1 bg-primary hover:bg-primary/80 text-white rounded-xl h-[44px] flex items-center justify-center gap-1.5"
                >
                  {isExporting ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      <span>Exporting...</span>
                    </>
                  ) : (
                    <>
                      <FolderPlus className="w-4 h-4" />
                      <span>Export Workspace</span>
                    </>
                  )}
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
