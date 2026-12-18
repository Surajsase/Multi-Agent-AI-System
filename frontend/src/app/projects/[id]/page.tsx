"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/store/auth";
import { FolderGit2, FileText, CheckSquare, Layers, Activity, ArrowLeft, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";

import { DocumentsTab } from "../components/DocumentsTab";
import { RequirementsTab } from "../components/RequirementsTab";
import { WorkflowsTab } from "../components/WorkflowsTab";
import { ReportsTab } from "../components/ReportsTab";
import { DeploymentDashboard } from "../components/DeploymentDashboard";
import { Terminal } from "lucide-react";

export default function WorkspacePage() {
  const { id } = useParams() as { id: string };
  const router = useRouter();
  const { token, logout } = useAuthStore();
  const [activeTab, setActiveTab] = useState("documents");

  useEffect(() => {
    if (!token) {
      router.push("/login");
    }
  }, [token, router]);

  if (!token) {
    return null;
  }

  const tabs = [
    { id: "documents", label: "Documents", icon: FileText },
    { id: "requirements", label: "Requirements", icon: CheckSquare },
    { id: "workflows", label: "Workflows & Agents", icon: Layers },
    { id: "reports", label: "Reports", icon: Activity },
    { id: "deployments", label: "Deployments", icon: Terminal },
  ];

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)]">
      {/* Workspace Header */}
      <header className="p-6 border-b border-white/10 glass-panel z-10 flex-shrink-0">
        <div className="flex items-center space-x-4 mb-4">
          <Button variant="ghost" size="sm" onClick={() => router.push("/projects")} className="text-muted-foreground hover:text-white hover:bg-white/5">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to Projects
          </Button>
        </div>
        <div className="flex justify-between items-end">
          <div>
            <h2 className="text-3xl font-bold flex items-center space-x-3">
              <FolderGit2 className="text-primary w-8 h-8" />
              <span>Workspace <span className="text-muted-foreground text-xl ml-2 font-mono">{id.split('-')[0]}</span></span>
            </h2>
            <p className="text-muted-foreground mt-2">Isolated environment for your project documents, requirements, and multi-agent execution.</p>
          </div>
        </div>

        {/* Tabs Navigation */}
        <div className="flex space-x-1 mt-6 border-b border-white/10">
          {tabs.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-2 px-6 py-3 border-b-2 font-medium text-sm transition-all duration-200 ${
                activeTab === tab.id 
                  ? "border-primary text-primary" 
                  : "border-transparent text-muted-foreground hover:text-white hover:border-white/20"
              }`}
            >
              <tab.icon className="w-4 h-4" />
              <span>{tab.label}</span>
            </button>
          ))}
        </div>
      </header>

      {/* Workspace Content Area */}
      <main className="flex-1 overflow-y-auto p-6 relative">
        {activeTab === "documents" && <DocumentsTab projectId={id} token={token} />}
        {activeTab === "requirements" && <RequirementsTab projectId={id} token={token} />}
        {activeTab === "workflows" && <WorkflowsTab projectId={id} token={token} />}
        {activeTab === "reports" && <ReportsTab projectId={id} token={token} />}
        {activeTab === "deployments" && <DeploymentDashboard projectId={id} token={token} />}
      </main>
    </div>
  );
}
