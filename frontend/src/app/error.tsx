"use client";

import { useEffect } from "react";
import { AlertCircle, RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    // Log the error to an observability service
    console.error("Global Layout Catch:", error);
  }, [error]);

  return (
    <div className="flex-1 flex flex-col items-center justify-center p-8 bg-[#0b0b12] text-white">
      <div className="max-w-md w-full glass-panel p-8 rounded-3xl border border-red-500/20 text-center space-y-6 shadow-[0_0_50px_rgba(239,68,68,0.1)]">
        <div className="inline-flex p-4 rounded-2xl bg-red-500/10 text-red-400 border border-red-500/20 mb-2">
          <AlertCircle className="w-12 h-12" />
        </div>
        
        <div className="space-y-2">
          <h2 className="text-2xl font-bold tracking-tight text-white">Application Error</h2>
          <p className="text-muted-foreground text-sm leading-relaxed">
            A critical error occurred while rendering this view. Your session has been preserved.
          </p>
        </div>

        <div className="p-4 rounded-xl bg-black/40 border border-white/5 text-xs font-mono text-red-300 text-left max-h-[120px] overflow-y-auto whitespace-pre-wrap">
          {error.message || "Unknown rendering exception"}
        </div>

        <div className="flex gap-4 justify-center">
          <Button
            onClick={() => window.location.reload()}
            variant="outline"
            className="border-white/10 text-white hover:bg-white/5"
          >
            Refresh Page
          </Button>
          <Button
            onClick={() => reset()}
            className="bg-primary hover:bg-primary/95 text-white"
          >
            <RotateCcw className="w-4 h-4 mr-2" />
            Try Again
          </Button>
        </div>
      </div>
    </div>
  );
}
