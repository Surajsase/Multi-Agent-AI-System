import { useState, useRef, useEffect } from 'react';
import { Send, User, Bot, Loader2, Paperclip, X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle } from '@/components/ui/card';

interface ChatPanelProps {
  agentName: string;
  onExecute: (task: string, filePath?: string) => Promise<void>;
  isExecuting: boolean;
  result: string | null;
}

export function ChatPanel({ agentName, onExecute, isExecuting, result }: ChatPanelProps) {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState<{role: 'user' | 'agent', content: string}[]>([]);
  const [uploadedFile, setUploadedFile] = useState<{name: string, path: string} | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  
  const scrollRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const renderMessageContent = (content: string) => {
    const urlRegex = /(https?:\/\/[^\s]+)/g;
    const parts = content.split(urlRegex);
    return parts.map((part, i) => {
      if (part.match(urlRegex)) {
        return (
          <a key={i} href={part} target="_blank" rel="noopener noreferrer" className="text-primary hover:underline font-medium">
            {part}
          </a>
        );
      }
      return <span key={i}>{part}</span>;
    });
  };

  useEffect(() => {
    if (result) {
      setMessages(prev => [...prev, { role: 'agent', content: result }]);
    }
  }, [result]);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isExecuting]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || !agentName || isExecuting || isUploading) return;
    
    let userMessageContent = input;
    if (uploadedFile) {
      userMessageContent += `\n[Attached File: ${uploadedFile.name}]`;
    }
    setMessages(prev => [...prev, { role: 'user', content: userMessageContent }]);
    
    onExecute(input, uploadedFile?.path);
    setInput('');
    setUploadedFile(null); // Clear attachment after sending
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;
    
    const file = files[0];
    setIsUploading(true);
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
      const backendUrl = `${window.location.protocol}//${window.location.hostname}:8000`;
      const response = await fetch(`${backendUrl}/api/v1/playground/upload`, {
        method: 'POST',
        body: formData,
      });
      
      if (!response.ok) {
        throw new Error('Failed to upload file');
      }
      
      const data = await response.json();
      setUploadedFile({
        name: file.name,
        path: data.file_path
      });
    } catch (err: any) {
      alert(`Upload error: ${err.message}`);
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = ''; // Reset input
      }
    }
  };

  return (
    <Card className="flex flex-col h-full glass-panel border-white/10 shadow-2xl overflow-hidden relative">
      <CardHeader className="bg-black/20 border-b border-white/5 pb-4">
        <CardTitle className="text-sm font-medium tracking-wide flex justify-between">
          <span>Conversation</span>
          {agentName ? (
            <span className="text-emerald-400 text-xs px-2 py-1 bg-emerald-400/10 rounded-full">{agentName}</span>
          ) : (
            <span className="text-amber-400 text-xs px-2 py-1 bg-amber-400/10 rounded-full">Select Agent</span>
          )}
        </CardTitle>
      </CardHeader>
      
      <div className="flex-1 overflow-y-auto p-4 space-y-4" ref={scrollRef}>
        {messages.length === 0 ? (
          <div className="h-full flex items-center justify-center text-muted-foreground text-sm">
            Select an agent and send a task to begin.
          </div>
        ) : (
          messages.map((msg, i) => (
            <div key={i} className={`flex gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${
                msg.role === 'user' ? 'bg-primary text-primary-foreground' : 'bg-secondary text-secondary-foreground'
              }`}>
                {msg.role === 'user' ? <User size={16} /> : <Bot size={16} />}
              </div>
              <div className={`p-3 rounded-lg max-w-[80%] whitespace-pre-wrap ${
                msg.role === 'user' ? 'bg-primary/20 text-foreground' : 'bg-white/5 text-foreground border border-white/10'
              }`}>
                {renderMessageContent(msg.content)}
              </div>
            </div>
          ))
        )}
        
        {isExecuting && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-secondary text-secondary-foreground flex items-center justify-center shrink-0">
              <Bot size={16} />
            </div>
            <div className="p-4 rounded-lg bg-white/5 border border-white/10 flex items-center gap-2">
              <Loader2 size={16} className="animate-spin text-primary" />
              <span className="text-sm text-muted-foreground">Agent is thinking...</span>
            </div>
          </div>
        )}
      </div>

      <div className="p-4 bg-black/20 border-t border-white/5">
        <form onSubmit={handleSubmit} className="flex flex-col gap-2">
          {/* File Attachment Status Bar */}
          {(uploadedFile || isUploading) && (
            <div className="flex items-center gap-2 px-1 py-1 text-xs">
              {isUploading ? (
                <div className="flex items-center gap-1.5 text-muted-foreground">
                  <Loader2 size={12} className="animate-spin text-primary" />
                  <span>Uploading file...</span>
                </div>
              ) : (
                <div className="flex items-center gap-1.5 bg-white/5 border border-white/10 rounded-md px-2 py-1 text-emerald-400">
                  <Paperclip size={12} />
                  <span className="truncate max-w-[200px]">{uploadedFile?.name}</span>
                  <button
                    type="button"
                    onClick={() => setUploadedFile(null)}
                    className="hover:text-red-400 transition-colors ml-1"
                  >
                    <X size={12} />
                  </button>
                </div>
              )}
            </div>
          )}

          <div className="flex gap-2 items-center">
            {/* Hidden File Input */}
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileChange}
              className="hidden"
              disabled={!agentName || isExecuting || isUploading}
            />
            
            {/* Paperclip Button */}
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              disabled={!agentName || isExecuting || isUploading}
              className="p-3 bg-white/5 hover:bg-white/10 border border-white/10 rounded-md text-muted-foreground hover:text-foreground transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              title="Attach a file (CSV, JSON, etc.)"
            >
              <Paperclip size={18} />
            </button>

            <input
              value={input}
              onChange={e => setInput(e.target.value)}
              disabled={!agentName || isExecuting}
              placeholder={agentName ? `Send a task to ${agentName}...` : "Select an agent first"}
              className="flex-1 bg-black/40 border border-white/10 rounded-md p-3 text-sm focus:outline-none focus:border-primary transition-colors disabled:opacity-50"
            />
            <Button 
              type="submit" 
              disabled={!input.trim() || !agentName || isExecuting || isUploading} 
              className="bg-primary hover:bg-primary/80 h-[46px] w-[46px]"
            >
              <Send size={18} />
            </Button>
          </div>
        </form>
      </div>
    </Card>
  );
}
