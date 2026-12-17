export function SkeletonLoader() {
  return (
    <div className="space-y-6 animate-pulse">
      {/* Score row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="md:col-span-1 flex flex-col items-center gap-4 card p-6">
          <div className="skeleton w-44 h-44 rounded-full" />
          <div className="skeleton w-24 h-4 rounded" />
        </div>
        <div className="md:col-span-2 card p-6 flex items-center justify-center">
          <div className="w-full h-52 skeleton rounded-xl" />
        </div>
      </div>
      {/* Keyword chips */}
      <div className="card p-6 space-y-4">
        <div className="skeleton w-40 h-5 rounded" />
        <div className="flex flex-wrap gap-2">
          {Array.from({ length: 12 }).map((_, i) => (
            <div key={i} className="skeleton h-7 rounded-lg" style={{ width: `${60 + (i % 4) * 20}px` }} />
          ))}
        </div>
      </div>
      {/* Suggestions */}
      <div className="card p-6 space-y-3">
        <div className="skeleton w-48 h-5 rounded" />
        {Array.from({ length: 3 }).map((_, i) => (
          <div key={i} className="skeleton w-full h-16 rounded-xl" />
        ))}
      </div>
    </div>
  )
}
