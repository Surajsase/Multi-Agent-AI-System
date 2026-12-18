import { useState } from 'react';
import { useAuthStore } from '@/lib/store/auth';
import { Send, CheckCircle, XCircle } from 'lucide-react';

interface WarRoomInterventionProps {
  executionId: string;
  nodeId: string;
  draftPayload: any;
  onSubmitted: () => void;
}

export default function WarRoomIntervention({ executionId, nodeId, draftPayload, onSubmitted }: WarRoomInterventionProps) {
  const { token } = useAuthStore();
  const [feedback, setFeedback] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (action: 'approve' | 'feedback' | 'cancel') => {
    setIsSubmitting(true);
    try {
      const res = await fetch(`/api/v1/executions/${executionId}/nodes/${nodeId}/feedback`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({ action, message: feedback })
      });
      if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
      onSubmitted();
      onSubmitted();
    } catch (e) {
      console.error(e);
      alert('Failed to submit feedback');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="absolute inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-6 animate-in fade-in duration-300">
      <div className="bg-[#12121a] border border-cyan-500/30 rounded-xl shadow-2xl w-full max-w-4xl max-h-full flex flex-col overflow-hidden ring-1 ring-cyan-500/20">
        <div className="p-4 border-b border-white/10 bg-gradient-to-r from-cyan-900/30 to-blue-900/30 flex justify-between items-center">
          <div>
            <h2 className="text-lg font-bold text-cyan-400">War Room Intervention Required</h2>
            <p className="text-xs text-cyan-200/70">Node: {nodeId} is waiting for your approval.</p>
          </div>
          <div className="px-3 py-1 bg-cyan-500/20 text-cyan-400 rounded-full text-xs font-bold animate-pulse border border-cyan-500/30">
            AWAITING HUMAN
          </div>
        </div>
        
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          <h3 className="text-sm font-semibold text-white/80">Current Draft Output:</h3>
          <div className="bg-black/50 rounded-lg border border-white/5 p-4 overflow-x-auto">
            <pre className="text-xs text-gray-300 font-mono">
              {typeof draftPayload === 'object' ? JSON.stringify(draftPayload, null, 2) : String(draftPayload)}
            </pre>
          </div>
        </div>

        <div className="p-4 border-t border-white/10 bg-black/30 flex flex-col gap-4">
          <textarea
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            placeholder="Type your revision feedback here..."
            className="w-full h-24 bg-black/40 border border-white/10 rounded-lg p-3 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-1 focus:ring-cyan-500 transition-all"
            disabled={isSubmitting}
          />
          <div className="flex items-center justify-end space-x-3">
            <button
              onClick={() => handleSubmit('cancel')}
              disabled={isSubmitting}
              className="flex items-center px-4 py-2 bg-red-500/10 text-red-400 hover:bg-red-500/20 border border-red-500/20 rounded-md transition-colors text-sm font-medium disabled:opacity-50"
            >
              <XCircle className="w-4 h-4 mr-2" />
              Cancel Execution
            </button>
            <button
              onClick={() => handleSubmit('feedback')}
              disabled={isSubmitting || !feedback.trim()}
              className="flex items-center px-4 py-2 bg-blue-500/10 text-blue-400 hover:bg-blue-500/20 border border-blue-500/20 rounded-md transition-colors text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Send className="w-4 h-4 mr-2" />
              Send Revision Request
            </button>
            <button
              onClick={() => handleSubmit('approve')}
              disabled={isSubmitting}
              className="flex items-center px-6 py-2 bg-cyan-500 text-black hover:bg-cyan-400 rounded-md transition-colors text-sm font-bold disabled:opacity-50 shadow-lg shadow-cyan-500/20"
            >
              <CheckCircle className="w-4 h-4 mr-2" />
              Approve & Continue
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
