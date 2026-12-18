"use client";

import React, { Component, ErrorInfo, ReactNode } from "react";
import { AlertTriangle, RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
  onReset?: () => void;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    error: null,
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error("Uncaught error:", error, errorInfo);
  }

  private handleReset = () => {
    this.setState({ hasError: false, error: null });
    if (this.props.onReset) {
      this.props.onReset();
    }
  };

  public render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      return (
        <div className="flex flex-col items-center justify-center p-8 rounded-2xl bg-red-500/5 border border-red-500/10 text-center space-y-4 my-4 max-w-lg mx-auto">
          <div className="p-3 rounded-full bg-red-500/10 text-red-400 border border-red-500/20">
            <AlertTriangle className="w-6 h-6 animate-bounce" />
          </div>
          <div className="space-y-2">
            <h3 className="font-semibold text-lg text-white">Component Crashed</h3>
            <p className="text-sm text-muted-foreground max-w-sm">
              {this.state.error?.message || "An unexpected rendering error occurred."}
            </p>
          </div>
          <Button
            onClick={this.handleReset}
            variant="outline"
            size="sm"
            className="border-red-500/30 hover:bg-red-500/10 text-red-300 hover:text-red-200"
          >
            <RotateCcw className="w-3.5 h-3.5 mr-2" />
            Reload Component
          </Button>
        </div>
      );
    }

    return this.props.children;
  }
}
