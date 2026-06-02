import { LogEntry } from "@/services/api";

export function LiveLog({ logs }: { logs: LogEntry[] }) {
  return (
    <section className="rounded-md border border-line bg-[#07101d] p-4">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-lg font-semibold">Live Activity Feed</h2>
        <span className="rounded bg-signal/15 px-2 py-1 text-xs text-signal">AUTO</span>
      </div>
      <div className="console-scroll h-80 overflow-y-auto font-mono text-sm leading-7 text-slate-300">
        {logs.map((log) => (
          <p key={log.id}>
            <span className="text-signal">[{new Date(log.timestamp).toLocaleTimeString()}]</span>{" "}
            {log.worker ? <span className="text-cyan-300">{log.worker}</span> : null} {log.message}
          </p>
        ))}
      </div>
    </section>
  );
}
