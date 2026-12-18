import { Skeleton } from "@/components/ui/Skeleton"
import { ShieldAlert } from "lucide-react"

export default function ObservabilityLoading() {
  return (
    <div className="p-8 space-y-8 max-w-7xl mx-auto w-full">
      <div className="flex justify-between items-center">
        <div className="space-y-2">
          <Skeleton className="h-8 w-[250px]" />
          <Skeleton className="h-4 w-[380px]" />
        </div>
        <Skeleton className="h-10 w-[120px] rounded-xl" />
      </div>

      {/* Observability Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="p-6 rounded-2xl border border-white/5 bg-white/[0.02] space-y-4">
            <Skeleton className="h-4 w-1/2" />
            <Skeleton className="h-8 w-1/3" />
          </div>
        ))}
      </div>

      {/* Tabs Placeholder */}
      <div className="space-y-6">
        <div className="flex gap-2 border-b border-white/5 pb-px">
          <Skeleton className="h-10 w-[120px] rounded-t-lg" />
          <Skeleton className="h-10 w-[120px] rounded-t-lg" />
        </div>

        {/* Filtering & Logs Table Skeletal Layout */}
        <div className="space-y-4">
          <div className="flex gap-3 flex-wrap">
            <Skeleton className="h-10 w-[160px] rounded-xl" />
            <Skeleton className="h-10 w-[160px] rounded-xl" />
            <Skeleton className="h-10 w-[180px] rounded-xl" />
            <Skeleton className="h-10 w-[240px] rounded-xl ml-auto" />
          </div>

          <div className="border border-white/5 rounded-2xl overflow-hidden bg-white/[0.01]">
            <div className="p-4 border-b border-white/5 bg-white/[0.02]">
              <div className="grid grid-cols-4 gap-4">
                <Skeleton className="h-4 w-1/4" />
                <Skeleton className="h-4 w-1/3" />
                <Skeleton className="h-4 w-1/2" />
                <Skeleton className="h-4 w-1/6" />
              </div>
            </div>
            <div className="divide-y divide-white/5 p-2">
              {[...Array(6)].map((_, i) => (
                <div key={i} className="p-4 grid grid-cols-4 gap-4">
                  <Skeleton className="h-4 w-1/3" />
                  <Skeleton className="h-4 w-1/2" />
                  <Skeleton className="h-4 w-2/3" />
                  <Skeleton className="h-4 w-1/4" />
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
