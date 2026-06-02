import { LucideIcon } from "lucide-react";

export function StatCard({ label, value, icon: Icon }: { label: string; value: string | number; icon: LucideIcon }) {
  return (
    <article className="rounded-md border border-line bg-panel p-5 shadow-glow">
      <div className="mb-4 flex items-center justify-between">
        <span className="text-sm text-slate-400">{label}</span>
        <Icon className="text-signal" size={20} />
      </div>
      <strong className="text-3xl font-semibold">{value}</strong>
    </article>
  );
}
