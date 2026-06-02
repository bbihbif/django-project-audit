export function ProgressBar({ value }: { value: number }) {
  return (
    <div>
      <div className="mb-2 flex justify-between text-sm text-slate-300">
        <span>Progress</span>
        <span>{value}%</span>
      </div>
      <div className="h-3 overflow-hidden rounded-full bg-ink">
        <div className="h-full rounded-full bg-signal transition-all" style={{ width: `${value}%` }} />
      </div>
    </div>
  );
}
