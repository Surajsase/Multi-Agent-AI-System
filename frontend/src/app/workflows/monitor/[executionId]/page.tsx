"use client";

import { useEffect, useState } from 'react';
import { io, Socket } from 'socket.io-client';
import { useAuthStore } from '@/lib/store/auth';
import { Activity, Server, Loader2 } from 'lucide-react';
import dynamic from 'next/dynamic';
import LogTerminal from './components/LogTerminal';
import StatusTimeline from './components/StatusTimeline';
import ExecutionResults from './components/ExecutionResults';
import WarRoomIntervention from './components/WarRoomIntervention';
import { ReactFlowProvider } from 'reactflow';

const ExecutionGraph = dynamic(() => import('./components/ExecutionGraph'), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full bg-[#0b0b12] flex flex-col items-center justify-center text-muted-foreground text-sm space-y-2">
      <Loader2 className="w-6 h-6 animate-spin text-primary" />
      <span>Loading Telemetry Graph...</span>
    </div>
  )
});

import { useParams } from 'next/navigation';

export default function MonitorPage() {
  const params = useParams();
  const executionId = params.executionId as string;
  const { token } = useAuthStore();
  const [socket, setSocket] = useState<Socket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  
  const [status, setStatus] = useState<string>('STARTING');
  const [logs, setLogs] = useState<any[]>([]);
  const [activePhase, setActivePhase] = useState<string | null>(null);
  const [workflowDef, setWorkflowDef] = useState<{ nodes: any[], edges: any[] }>({ nodes: [], edges: [] });
  const [executionResult, setExecutionResult] = useState<any>(null);

  useEffect(() => {
    if (!token) return;

    let pollingInterval: NodeJS.Timeout | null = null;
    let isMounted = true;

    const fetchFullState = async () => {
      try {
        // Fetch status + result
        const res = await fetch(`/api/v1/executions/${executionId}`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok && isMounted) {
          const data = await res.json();
          setStatus(data.status);
          if (data.result) setExecutionResult(data.result);
          
          // If done, stop polling
          if (data.status === 'COMPLETED' || data.status === 'FAILED') {
            if (pollingInterval) clearInterval(pollingInterval);
            setActivePhase(null);
          }
        }

        // Fetch logs
        const logsRes = await fetch(`/api/v1/executions/${executionId}/logs`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (logsRes.ok && isMounted) {
          const historicalLogs = await logsRes.json();
          if (historicalLogs.length > 0) {
            setLogs(historicalLogs);
            setActivePhase(historicalLogs[historicalLogs.length - 1].phase);
          }
        }
      } catch (e) {
        console.error(e);
      }
    };

    // Fetch Workflow Graph Definition
    const fetchWorkflow = async () => {
      try {
        const res = await fetch(`/api/v1/executions/${executionId}/workflow`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok) {
          const data = await res.json();
          setWorkflowDef(data);
        }
      } catch (e) {
        console.error("Failed to load workflow definition", e);
      }
    };

    fetchWorkflow();

    // Initial fetch immediately
    fetchFullState();
    
    // Poll every 2 seconds as a reliable fallback (socket may miss fast completions)
    pollingInterval = setInterval(fetchFullState, 2000);

    // Setup Socket.IO (Direct connection to backend)
    const newSocket = io('http://localhost:8000', {
      transports: ['websocket', 'polling']
    });

    newSocket.on('connect', () => {
      console.log('Socket.IO Connected');
      setIsConnected(true);
      newSocket.emit('join_execution', executionId);
      // Re-fetch state immediately after joining in case we missed events
      fetchFullState();
    });

    newSocket.on('disconnect', () => {
      setIsConnected(false);
    });

    newSocket.on('log', (data) => {
      setLogs((prev) => {
        // Avoid duplicate logs
        const isDuplicate = prev.some(l => l.id === data.id);
        if (isDuplicate) return prev;
        return [...prev, data];
      });
      setActivePhase(data.phase);
    });

    newSocket.on('execution_status', (data) => {
      if (data.execution_id === executionId && isMounted) {
        setStatus(data.status);
        if (data.status === 'COMPLETED' || data.status === 'FAILED') {
          setActivePhase(null);
          if (pollingInterval) clearInterval(pollingInterval);
          fetchFullState();
        }
      }
    });

    setSocket(newSocket);

    return () => {
      isMounted = false;
      if (pollingInterval) clearInterval(pollingInterval);
      newSocket.emit('leave_execution', executionId);
      newSocket.disconnect();
    };
  }, [executionId, token]);

  const isWaiting = activePhase === 'waiting';
  const waitingLog = isWaiting ? [...logs].reverse().find(l => l.phase === 'waiting') : null;
  let draftPayload = null;
  if (waitingLog && waitingLog.message) {
      try {
          const parsed = JSON.parse(waitingLog.message);
          draftPayload = parsed.draft || parsed;
      } catch (e) {
          draftPayload = waitingLog.message;
      }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)]">
      <header className="p-4 border-b border-white/10 glass-panel flex justify-between items-center z-10 relative">
        <div>
          <h2 className="text-xl font-bold flex items-center space-x-2">
            <Activity className="text-primary w-5 h-5" />
            <span>Execution Monitor</span>
          </h2>
          <p className="text-xs text-muted-foreground mt-1">ID: {executionId}</p>
        </div>
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2">
            <Server className={`w-4 h-4 ${isConnected ? 'text-green-500' : 'text-red-500'}`} />
            <span className="text-xs font-medium text-white">
              {isConnected ? 'Live' : 'Disconnected'}
            </span>
          </div>
          <div className={`px-3 py-1 rounded-full border text-xs font-bold ${status === 'RUNNING' ? 'border-primary text-primary bg-primary/10 animate-pulse' : status === 'COMPLETED' ? 'border-green-500 text-green-500 bg-green-500/10' : status === 'FAILED' ? 'border-red-500 text-red-500 bg-red-500/10' : 'border-white/20 text-muted-foreground'}`}>
            {status}
          </div>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        <div className="w-1/4 border-r border-white/10 bg-card/50 flex flex-col">
          <StatusTimeline activePhase={activePhase} status={status} />
        </div>
        
        <div className="flex-1 flex flex-col">
          <div className={`relative ${executionResult ? 'h-[20%]' : 'h-1/2'} border-b border-white/10 transition-all duration-500`}>
            <ReactFlowProvider>
              <ExecutionGraph workflowDef={workflowDef} activePhase={activePhase} />
            </ReactFlowProvider>
          </div>
          <div className={`relative ${executionResult ? 'h-[20%]' : 'h-1/2'} bg-[#0b0b12] transition-all duration-500`}>
            <LogTerminal logs={logs} />
          </div>
          {executionResult && (
            <div className="relative flex-1 min-h-[60%] border-t border-white/10 animate-in slide-in-from-bottom-10 fade-in duration-500">
              <ExecutionResults result={executionResult} />
            </div>
          )}
        </div>
      </div>
      
      {isWaiting && waitingLog && (
        <WarRoomIntervention 
          executionId={executionId}
          nodeId={waitingLog.agent_name}
          draftPayload={draftPayload}
          onSubmitted={() => {
            // The polling/socket will automatically pick up the phase change to 'running' or 'success'
          }}
        />
      )}
    </div>
  );
}
