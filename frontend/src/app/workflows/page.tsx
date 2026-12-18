"use client";

import dynamic from "next/dynamic";
import { Loader2 } from "lucide-react";

// Code-split ReactFlow editor to prevent bloating initial page bundle size & optimize Lighthouse TTI
const DynamicWorkflowVisualizer = dynamic(
  () => import("./components/WorkflowBuilderWrapper"),
  {
    ssr: false,
    loading: () => (
      <div className="flex-1 flex flex-col items-center justify-center bg-[#0b0b12] text-muted-foreground text-sm space-y-4 h-[calc(100vh-4rem)] w-full">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
        <span>Loading Workflow Engine Canvas...</span>
      </div>
    )
  }
);

export default function WorkflowsPage() {
  return <DynamicWorkflowVisualizer />;
}
