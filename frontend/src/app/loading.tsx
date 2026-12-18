import { Skeleton } from "@/components/ui/Skeleton"

export default function GlobalLoading() {
  return (
    <div className="p-8 space-y-8 animate-pulse w-full max-w-7xl mx-auto">
      {/* Header Skeleton */}
      <div className="space-y-3">
        <Skeleton className="h-8 w-1/4" />
        <Skeleton className="h-4 w-1/3" />
      </div>

      {/* KPI Grid Skeleton */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {[...Array(5)].map((_, i) => (
          <div key={i} className="p-6 rounded-xl border border-white/5 bg-white/[0.02] space-y-4">
            <div className="flex justify-between items-start">
              <div className="space-y-2 flex-1">
                <Skeleton className="h-4 w-2/3" />
                <Skeleton className="h-8 w-1/2" />
              </div>
              <Skeleton className="h-10 w-10 rounded-xl" />
            </div>
          </div>
        ))}
      </div>

      {/* Charts / Panels Skeleton */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="p-6 rounded-2xl border border-white/5 bg-white/[0.02] h-[300px] flex flex-col justify-between">
          <Skeleton className="h-6 w-1/3" />
          <Skeleton className="h-4/5 w-full rounded-lg" />
        </div>
        <div className="p-6 rounded-2xl border border-white/5 bg-white/[0.02] h-[300px] flex flex-col justify-between">
          <Skeleton className="h-6 w-1/3" />
          <Skeleton className="h-4/5 w-full rounded-lg" />
        </div>
      </div>
    </div>
  )
}
