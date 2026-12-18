import { Skeleton } from "@/components/ui/Skeleton"

export default function ProjectsLoading() {
  return (
    <div className="p-8 space-y-8 max-w-7xl mx-auto w-full">
      <div className="flex justify-between items-center">
        <div className="space-y-2">
          <Skeleton className="h-8 w-[200px]" />
          <Skeleton className="h-4 w-[320px]" />
        </div>
        <Skeleton className="h-10 w-[140px] rounded-xl" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {[...Array(6)].map((_, i) => (
          <div key={i} className="p-6 rounded-2xl border border-white/5 bg-white/[0.02] space-y-6">
            <div className="space-y-3">
              <Skeleton className="h-6 w-3/4" />
              <Skeleton className="h-4 w-5/6" />
            </div>
            
            <div className="space-y-2">
              <Skeleton className="h-3 w-1/3" />
              <div className="flex -space-x-2">
                {[...Array(3)].map((_, j) => (
                  <Skeleton key={j} className="h-8 w-8 rounded-full border-2 border-[#0b0b12]" />
                ))}
              </div>
            </div>

            <div className="flex justify-between items-center pt-4 border-t border-white/5">
              <Skeleton className="h-3 w-1/4" />
              <Skeleton className="h-8 w-1/3 rounded-lg" />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
