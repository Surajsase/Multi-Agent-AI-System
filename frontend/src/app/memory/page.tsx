"use client";

import { Activity, Database, Sparkles, Layers } from "lucide-react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import ShortTermTab from "./components/ShortTermTab";
import LongTermTab from "./components/LongTermTab";
import VectorSearchTab from "./components/VectorSearchTab";
import MemoryGraphTab from "./components/MemoryGraphTab";
import { Database as NetworkIcon } from "lucide-react";

export default function MemoryExplorerPage() {
  return (
    <div className="flex flex-col h-[calc(100vh-4rem)]">
      <header className="p-6 border-b border-white/10 glass-panel flex justify-between items-center z-10 relative">
        <div>
          <h2 className="text-2xl font-bold flex items-center space-x-2">
            <Database className="text-primary w-6 h-6" />
            <span>Memory Explorer</span>
          </h2>
          <p className="text-muted-foreground text-sm mt-1">Manage Agent Short-Term (Redis) and Long-Term (ChromaDB) memories.</p>
        </div>
      </header>
      
      <main className="flex-1 p-6 overflow-y-auto">
        <Tabs defaultValue="short-term" className="h-full flex flex-col">
          <TabsList className="w-full justify-start bg-card/50 border border-white/10 h-12 p-1 mb-6 rounded-lg max-w-fit">
            <TabsTrigger value="short-term" className="data-[state=active]:bg-primary/20 data-[state=active]:text-primary flex items-center gap-2">
              <Activity className="w-4 h-4" />
              Short-Term Memory (Redis)
            </TabsTrigger>
            <TabsTrigger value="long-term" className="data-[state=active]:bg-primary/20 data-[state=active]:text-primary flex items-center gap-2">
              <Layers className="w-4 h-4" />
              Long-Term Memory (ChromaDB)
            </TabsTrigger>
            <TabsTrigger value="vector-search" className="data-[state=active]:bg-primary/20 data-[state=active]:text-primary flex items-center gap-2">
              <Sparkles className="w-4 h-4" />
              Vector Search
            </TabsTrigger>
            <TabsTrigger value="graph-map" className="data-[state=active]:bg-primary/20 data-[state=active]:text-primary flex items-center gap-2">
              <NetworkIcon className="w-4 h-4" />
              Knowledge Graph Map
            </TabsTrigger>
          </TabsList>
          
          <div className="flex-1 overflow-hidden bg-card/30 border border-white/10 rounded-xl">
            <TabsContent value="short-term" className="h-full m-0 p-0">
              <ShortTermTab />
            </TabsContent>
            
            <TabsContent value="long-term" className="h-full m-0 p-0">
              <LongTermTab />
            </TabsContent>
            
            <TabsContent value="vector-search" className="h-full m-0 p-0">
              <VectorSearchTab />
            </TabsContent>
            
            <TabsContent value="graph-map" className="h-full m-0 p-0 overflow-hidden relative">
              <MemoryGraphTab />
            </TabsContent>
          </div>
        </Tabs>
      </main>
    </div>
  );
}
