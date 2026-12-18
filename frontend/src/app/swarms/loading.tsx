import { Skeleton } from "@/components/ui/Skeleton"
import { Network } from "lucide-react"

export default function SwarmsLoading() {
  return (
    <div className="flex h-screen bg-[#0b0b12] text-white overflow-hidden w-full">
      {/* Sidebar Loader */}
      <aside className="w-80 border-r border-white/10 bg-[#0c0c16] flex flex-col h-full p-5 space-y-6">
        <div className="space-y-2">
          <Skeleton className="h-6 w-2/3" />
          <Skeleton className="h-4 w-1/2" />
        </div>
        <div className="space-y-2">
          <Skeleton className="h-4 w-1/3" />
          <Skeleton className="h-10 w-full rounded-xl" />
        </div>
        <div className="space-y-2">
          <Skeleton className="h-4 w-1/3" />
          <div className="grid grid-cols-3 gap-2">
            <Skeleton className="h-14 rounded-xl" />
            <Skeleton className="h-14 rounded-xl" />
            <Skeleton className="h-14 rounded-xl" />
          </div>
        </div>
        <div className="space-y-2">
          <Skeleton className="h-4 w-1/3" />
          <div className="space-y-1.5">
            <Skeleton className="h-8 w-full rounded-xl" />
            <Skeleton className="h-8 w-full rounded-xl" />
            <Skeleton className="h-8 w-full rounded-xl" />
          </div>
        </div>
        <div className="space-y-2">
          <Skeleton className="h-4 w-1/3" />
          <Skeleton className="h-24 w-full rounded-xl" />
        </div>
        <Skeleton className="h-11 w-full rounded-xl" />
      </aside>

      {/* Main Execution Arena Loader */}
      <main className="flex-1 flex flex-col relative h-full">
        <header className="p-4 border-b border-white/10 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Skeleton className="w-10 h-10 rounded-xl" />
            <div className="space-y-1.5">
              <Skeleton className="h-5 w-[150px]" />
              <Skeleton className="h-3.5 w-[200px]" />
            </div>
          </div>
          <Skeleton className="h-7 w-[100px] rounded-full" />
        </header>

        <div className="p-4 bg-[#0d0d17] border-b border-white/5 flex items-center gap-4 min-h-[76px]">
          <Skeleton className="h-9 w-24 rounded-xl" />
          <Skeleton className="h-9 w-24 rounded-xl" />
          <Skeleton className="h-9 w-24 rounded-xl" />
        </div>

        <div className="flex-1 flex overflow-hidden">
          <div className="flex-1 p-6 space-y-6 overflow-y-auto">
            <div className="h-full flex flex-col items-center justify-center text-muted-foreground">
              <Network className="w-16 h-16 opacity-10 mb-3 animate-pulse" />
              <Skeleton className="h-4 w-[250px]" />
            </div>
          </div>
          <div className="w-80 border-l border-white/10 bg-[#0a0a10] flex flex-col h-full">
            <div className="p-4 border-b border-white/5">
              <Skeleton className="h-4 w-1/3" />
            </div>
            <div className="p-4 space-y-2.5">
              <Skeleton className="h-3 w-3/4" />
              <Skeleton className="h-3 w-5/6" />
              <Skeleton className="h-3 w-2/3" />
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
