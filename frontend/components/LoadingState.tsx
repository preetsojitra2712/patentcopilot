export default function LoadingState() {
  return (
    <div className="glass-panel p-6">
      <p className="label">Analyzing</p>
      <div className="mt-2 flex items-center gap-2">
        <span className="h-2 w-2 animate-pulse rounded-full bg-cyan-300" />
        <span className="h-2 w-2 animate-pulse rounded-full bg-cyan-300 [animation-delay:120ms]" />
        <span className="h-2 w-2 animate-pulse rounded-full bg-cyan-300 [animation-delay:240ms]" />
      </div>
      <p className="mt-3 text-sm text-slate-300">Running simulated patent analysis agents...</p>
    </div>
  );
}
