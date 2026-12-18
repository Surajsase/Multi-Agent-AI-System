"use client";

import { useState, useRef, useEffect } from "react";
import { Mic, MicOff, Sparkles, Loader2, X, Wand2, AlertCircle, Square } from "lucide-react";

interface VoiceToSwarmProps {
  onGenerated: (nodes: any[], edges: any[], workflowName: string) => void;
  token: string | null;
}

export function VoiceToSwarm({ onGenerated, token }: VoiceToSwarmProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [statusMsg, setStatusMsg] = useState("");
  const [error, setError] = useState("");
  const [recordingSeconds, setRecordingSeconds] = useState(0);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    return () => {
      stopRecording();
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, []);

  const getAuthToken = () => {
    if (token) return token;
    try {
      const stored = localStorage.getItem("nexus-auth-storage");
      if (stored) return JSON.parse(stored).state.token;
    } catch (e) {}
    return null;
  };

  const startRecording = async () => {
    setError("");
    setStatusMsg("");
    chunksRef.current = [];
    setRecordingSeconds(0);

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

      // Choose best supported format
      const mimeType = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
        ? "audio/webm;codecs=opus"
        : MediaRecorder.isTypeSupported("audio/webm")
        ? "audio/webm"
        : "audio/ogg";

      const recorder = new MediaRecorder(stream, { mimeType });

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      recorder.onstop = async () => {
        // Stop microphone tracks
        stream.getTracks().forEach((t) => t.stop());

        if (chunksRef.current.length === 0) {
          setError("No audio recorded. Please try again.");
          return;
        }

        const audioBlob = new Blob(chunksRef.current, { type: mimeType });
        await transcribeAudio(audioBlob, mimeType);
      };

      recorder.start(250); // collect chunks every 250ms
      mediaRecorderRef.current = recorder;
      setIsListening(true);
      setStatusMsg("🔴 Recording... click Stop when done");

      // Countdown timer
      timerRef.current = setInterval(() => {
        setRecordingSeconds((s) => {
          if (s >= 59) {
            stopRecording();
            return 0;
          }
          return s + 1;
        });
      }, 1000);
    } catch (err: any) {
      if (err.name === "NotAllowedError" || err.name === "PermissionDeniedError") {
        setError("Microphone access denied. Please click the mic icon in your browser address bar and allow access.");
      } else if (err.name === "NotFoundError") {
        setError("No microphone found. Please connect a microphone and try again.");
      } else {
        setError("Could not access microphone: " + err.message);
      }
    }
  };

  const stopRecording = () => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
    }
    setIsListening(false);
    setRecordingSeconds(0);
  };

  const transcribeAudio = async (audioBlob: Blob, mimeType: string) => {
    setIsTranscribing(true);
    setStatusMsg("⚡ Transcribing with Groq Whisper...");

    try {
      const activeToken = getAuthToken();
      const ext = mimeType.includes("ogg") ? "ogg" : "webm";
      const formData = new FormData();
      formData.append("audio", audioBlob, `recording.${ext}`);

      const res = await fetch("http://localhost:8000/api/v1/workflows/transcribe-audio", {
        method: "POST",
        headers: { Authorization: `Bearer ${activeToken}` },
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Transcription failed (${res.status})`);
      }

      const data = await res.json();
      const text = data.transcript || "";

      if (!text.trim()) {
        setError("Couldn't understand the audio. Please speak more clearly or type below.");
        setStatusMsg("");
        return;
      }

      setTranscript(text);
      setStatusMsg("✅ Transcribed! Review the text and click Generate.");
    } catch (err: any) {
      setError("Transcription error: " + err.message);
      setStatusMsg("");
    } finally {
      setIsTranscribing(false);
    }
  };

  const handleGenerate = async () => {
    if (!transcript.trim()) {
      setError("Please provide a pipeline description first.");
      return;
    }
    setIsGenerating(true);
    setError("");
    setStatusMsg("🧠 AI is parsing your description and designing the DAG...");

    try {
      const activeToken = getAuthToken();
      const res = await fetch("http://localhost:8000/api/v1/workflows/generate-from-text", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${activeToken}`,
        },
        body: JSON.stringify({ description: transcript }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Server error ${res.status}`);
      }

      const data = await res.json();
      const rawNodes = data.nodes || [];
      const rawEdges = (data.edges || []).map((e: any) => ({
        ...e,
        animated: true,
        style: { stroke: "var(--color-primary)" },
      }));

      if (rawNodes.length === 0) throw new Error("AI returned no nodes. Try a more specific description.");

      const normalizedNodes = rawNodes.map((n: any) => ({
        ...n,
        type: n.data?.nodeType || n.type || "agent",
      }));

      const workflowName = data.workflow_name || "Generated Workflow";
      setStatusMsg(`✅ ${normalizedNodes.length} agents generated! Loading canvas...`);

      setTimeout(() => {
        onGenerated(normalizedNodes, rawEdges, workflowName);
        setIsOpen(false);
        setTranscript("");
        setStatusMsg("");
      }, 600);
    } catch (err: any) {
      setError(err.message);
      setStatusMsg("");
    } finally {
      setIsGenerating(false);
    }
  };

  const examples = [
    "Research a market, write a business plan, generate a pitch deck",
    "Analyze code, write docstrings, and format a README",
    "Scrape competitors, run SWOT analysis, write an executive report",
    "Plan a product, design UI, build frontend, then run QA tests",
  ];

  const isBusy = isListening || isTranscribing || isGenerating;

  return (
    <>
      {/* Toolbar button */}
      <button
        id="voice-to-swarm-btn"
        onClick={() => setIsOpen(true)}
        className="flex items-center space-x-2 bg-gradient-to-r from-violet-600/30 to-fuchsia-600/30 text-fuchsia-300 px-3 py-1.5 rounded-md border border-fuchsia-500/40 hover:from-violet-600/50 hover:to-fuchsia-600/50 hover:text-white transition-all text-sm font-medium shadow-[0_0_20px_rgba(168,85,247,0.4)]"
        title="NLP to DAG: Describe your pipeline in plain English"
      >
        <Wand2 className="w-4 h-4" />
        <span>AI Generate</span>
      </button>

      {/* Modal */}
      {isOpen && (
        <div className="fixed inset-0 z-[200] flex items-center justify-center p-4">
          <div
            className="absolute inset-0 bg-black/80 backdrop-blur-md"
            onClick={() => !isBusy && setIsOpen(false)}
          />

          <div className="relative w-full max-w-xl glass-card rounded-2xl border border-fuchsia-500/30 shadow-[0_0_80px_rgba(168,85,247,0.4)] overflow-hidden z-10">
            <div className="h-1 w-full bg-gradient-to-r from-violet-600 via-fuchsia-500 to-pink-500" />

            <div className="p-6">
              {/* Header */}
              <div className="flex items-center justify-between mb-5">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-gradient-to-br from-violet-600/40 to-fuchsia-600/40 rounded-xl border border-fuchsia-500/30">
                    <Wand2 className="w-5 h-5 text-fuchsia-400" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white">AI Workflow Generator</h3>
                    <p className="text-xs text-white/50">Powered by Groq Whisper · Speak or type</p>
                  </div>
                </div>
                {!isBusy && (
                  <button
                    onClick={() => setIsOpen(false)}
                    className="p-1.5 text-white/40 hover:text-white hover:bg-white/10 rounded-lg transition-all"
                  >
                    <X className="w-5 h-5" />
                  </button>
                )}
              </div>

              {/* Voice Section */}
              <div className="mb-4 p-4 bg-black/30 rounded-xl border border-white/10 flex items-center gap-4">
                <button
                  onClick={isListening ? stopRecording : startRecording}
                  disabled={isTranscribing || isGenerating}
                  className={`relative flex-shrink-0 w-14 h-14 rounded-full flex items-center justify-center transition-all duration-300 disabled:opacity-40 disabled:cursor-not-allowed ${
                    isListening
                      ? "bg-red-500/30 border-2 border-red-500 shadow-[0_0_30px_rgba(239,68,68,0.6)]"
                      : "bg-fuchsia-500/20 border-2 border-fuchsia-500/60 hover:bg-fuchsia-500/30 shadow-[0_0_15px_rgba(168,85,247,0.4)] cursor-pointer"
                  }`}
                >
                  {isListening && (
                    <span className="absolute inset-0 rounded-full border-2 border-red-400 animate-ping opacity-50" />
                  )}
                  {isListening ? (
                    <Square className="w-5 h-5 text-red-400 fill-red-400" />
                  ) : isTranscribing ? (
                    <Loader2 className="w-5 h-5 text-fuchsia-400 animate-spin" />
                  ) : (
                    <Mic className="w-6 h-6 text-fuchsia-400" />
                  )}
                </button>

                <div className="flex-1 min-w-0">
                  {isListening ? (
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-semibold text-red-400">Recording</span>
                        <span className="font-mono text-sm text-red-300">{recordingSeconds}s / 60s</span>
                      </div>
                      <p className="text-xs text-white/40 mt-0.5">Click the Stop button when done speaking</p>
                      {/* Audio wave animation */}
                      <div className="flex items-end gap-0.5 mt-2 h-5">
                        {[...Array(16)].map((_, i) => (
                          <div
                            key={i}
                            className="w-1 bg-red-500 rounded-full animate-pulse"
                            style={{
                              height: `${Math.random() * 100}%`,
                              animationDelay: `${i * 80}ms`,
                              animationDuration: `${400 + Math.random() * 400}ms`,
                            }}
                          />
                        ))}
                      </div>
                    </div>
                  ) : isTranscribing ? (
                    <div>
                      <p className="text-sm font-semibold text-fuchsia-400">Transcribing with Groq Whisper...</p>
                      <p className="text-xs text-white/40 mt-0.5">This takes 1-3 seconds</p>
                    </div>
                  ) : (
                    <div>
                      <p className="text-sm font-semibold text-white/80">Click to record</p>
                      <p className="text-xs text-white/40 mt-0.5">Uses your mic → Groq Whisper transcription (no Google)</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Text input */}
              <div className="mb-4">
                <label className="block text-xs font-medium text-white/50 mb-1.5 uppercase tracking-wider">
                  Or type your description
                </label>
                <textarea
                  value={transcript}
                  onChange={(e) => setTranscript(e.target.value)}
                  placeholder='e.g. "Research market trends, analyze the data, write a comprehensive report, then export a PDF"'
                  className="w-full bg-white/5 border border-white/10 rounded-xl p-4 text-white text-sm placeholder:text-white/25 focus:outline-none focus:border-fuchsia-500/60 focus:ring-2 focus:ring-fuchsia-500/20 resize-none h-28 transition-all"
                  disabled={isBusy}
                  autoFocus={!isListening}
                />
              </div>

              {/* Example pills */}
              <div className="mb-4 flex flex-wrap gap-2">
                {examples.map((ex, i) => (
                  <button
                    key={i}
                    onClick={() => setTranscript(ex)}
                    disabled={isBusy}
                    className="px-3 py-1.5 bg-white/5 hover:bg-fuchsia-500/20 border border-white/10 hover:border-fuchsia-500/40 rounded-full text-xs text-white/50 hover:text-white/90 transition-all"
                  >
                    {ex}
                  </button>
                ))}
              </div>

              {/* Status */}
              {statusMsg && (
                <div className="mb-4 p-3 bg-fuchsia-500/10 border border-fuchsia-500/20 rounded-xl text-sm text-fuchsia-300">
                  {statusMsg}
                </div>
              )}
              {error && (
                <div className="mb-4 p-3 bg-red-500/10 border border-red-500/20 rounded-xl text-sm text-red-400 flex items-start gap-2">
                  <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
                  <span>{error}</span>
                </div>
              )}

              {/* Generate */}
              <button
                onClick={handleGenerate}
                disabled={isBusy || !transcript.trim()}
                className="w-full flex items-center justify-center gap-2 py-3 bg-gradient-to-r from-violet-600 to-fuchsia-600 hover:from-violet-500 hover:to-fuchsia-500 text-white font-semibold rounded-xl shadow-[0_0_30px_rgba(168,85,247,0.4)] disabled:opacity-40 disabled:cursor-not-allowed transition-all"
              >
                {isGenerating ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span>Designing your swarm...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4" />
                    <span>Generate Workflow DAG</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
