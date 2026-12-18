import React from 'react';
import { CheckCircle2, Circle, Clock, XCircle } from 'lucide-react';

const phases = [
  { id: 'plan', label: 'Plan Generation' },
  { id: 'execute', label: 'DAG Execution' },
  { id: 'validate', label: 'Self-Correction' },
  { id: 'report', label: 'Finalizing Output' }
];

export default function StatusTimeline({ activePhase, status }: { activePhase: string | null, status: string }) {
  
  // Determine if a phase is done based on the activePhase order (simple linear assumption for UI demo)
  const getPhaseStatus = (phaseId: string, index: number) => {
    if (status === 'FAILED') return 'error';
    if (status === 'COMPLETED') return 'completed';
    if (!activePhase && status === 'STARTING') return index === 0 ? 'waiting' : 'waiting';
    
    const activeIndex = phases.findIndex(p => p.id === activePhase);
    
    if (index < activeIndex) return 'completed';
    if (index === activeIndex) return 'active';
    return 'waiting';
  };

  return (
    <div className="p-6 h-full overflow-y-auto">
      <h3 className="text-lg font-semibold text-white mb-6 uppercase tracking-wider text-sm">Execution Timeline</h3>
      
      <div className="space-y-8 relative before:absolute before:inset-0 before:ml-[15px] before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-white/10 before:to-transparent">
        
        {phases.map((phase, index) => {
          const state = getPhaseStatus(phase.id, index);
          
          return (
            <div key={phase.id} className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active">
              <div className={`flex items-center justify-center w-8 h-8 rounded-full border-4 border-[#0b0b12] shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2 shadow transition-all duration-300
                ${state === 'completed' ? 'bg-green-500' : state === 'active' ? 'bg-primary shadow-[0_0_15px_rgba(80,37,208,0.8)] animate-pulse' : state === 'error' ? 'bg-red-500' : 'bg-white/10'}`}
              >
                {state === 'completed' ? <CheckCircle2 className="w-4 h-4 text-[#0b0b12]" /> :
                 state === 'active' ? <Clock className="w-4 h-4 text-[#0b0b12]" /> :
                 state === 'error' ? <XCircle className="w-4 h-4 text-[#0b0b12]" /> :
                 <Circle className="w-4 h-4 text-[#0b0b12]" />}
              </div>
              
              <div className="w-[calc(100%-4rem)] md:w-[calc(50%-2.5rem)] p-4 rounded-xl border border-white/5 bg-white/5 backdrop-blur-sm">
                <div className="flex items-center justify-between space-x-2 mb-1">
                  <div className={`font-bold text-sm ${state === 'active' ? 'text-primary' : state === 'completed' ? 'text-green-400' : 'text-white/60'}`}>
                    {phase.label}
                  </div>
                </div>
                <div className="text-xs text-muted-foreground">
                  {state === 'active' ? 'Agent is currently processing this phase...' :
                   state === 'completed' ? 'Phase completed successfully.' :
                   state === 'error' ? 'Execution halted due to error.' :
                   'Pending execution.'}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
