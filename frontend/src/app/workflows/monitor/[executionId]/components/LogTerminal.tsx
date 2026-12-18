import React, { useEffect, useRef } from 'react';
import { Terminal } from 'lucide-react';

export default function LogTerminal({ logs }: { logs: any[] }) {
  const terminalEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (terminalEndRef.current) {
      terminalEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs]);

  return (
    <div className="absolute inset-0 flex flex-col">
      <div className="flex items-center space-x-2 px-4 py-2 border-b border-white/10 bg-black/40 text-muted-foreground text-xs font-mono uppercase tracking-widest z-10">
        <Terminal className="w-4 h-4" />
        <span>Execution Terminal</span>
      </div>
      <div className="flex-1 p-4 overflow-y-auto font-mono text-sm space-y-2 bg-[#050505]">
        {logs.map((log, i) => {
          const timestamp = log.timestamp || log.created_at;
          const message = log.message || log.log_message;
          return (
            <div key={i} className="flex space-x-3 text-white/80 break-words">
              <span className="text-muted-foreground whitespace-nowrap">
                [{timestamp ? new Date(typeof timestamp === 'string' ? timestamp + (timestamp.endsWith('Z') ? '' : 'Z') : timestamp).toLocaleTimeString() : 'N/A'}]
              </span>
              <span className="text-blue-400 whitespace-nowrap font-bold">
                [{log.agent_name}]
              </span>
              <span className="text-purple-400 whitespace-nowrap">
                [{log.phase}]
              </span>
              <span className={log.phase === 'error' ? 'text-red-400' : 'text-green-400'}>
                {message}
              </span>
            </div>
          );
        })}
        {logs.length === 0 && (
          <div className="text-muted-foreground italic">Waiting for execution logs...</div>
        )}
        <div ref={terminalEndRef} />
      </div>
    </div>
  );
}
