"use client";

import { useEffect, useState } from "react";
import { Pause, RotateCcw } from "lucide-react";
import { api, Worker } from "@/services/api";

export default function WorkersPage() {
  const [workers, setWorkers] = useState<Worker[]>([]);

  async function load() {
    const response = await api.get("/workers");
    setWorkers(response.data);
  }

  useEffect(() => {
    load();
  }, []);

  async function action(workerId: string, mode: "restart" | "pause") {
    await api.post(`/workers/${workerId}/${mode}`);
    load();
  }

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm uppercase tracking-[0.35em] text-signal">Fleet</p>
        <h1 className="mt-2 text-4xl font-bold">Workers Monitoring</h1>
      </header>
      <section className="rounded-md border border-line bg-panel p-5">
        <table className="w-full text-left text-sm">
          <thead className="text-slate-400">
            <tr>
              <th className="py-3">Worker</th>
              <th>Status</th>
              <th>Tasks</th>
              <th>Controls</th>
            </tr>
          </thead>
          <tbody>
            {workers.map((worker) => (
              <tr key={worker.id} className="border-t border-line">
                <td className="py-4 font-medium">{worker.id}</td>
                <td><span className="rounded bg-signal/15 px-2 py-1 text-signal">{worker.status}</span></td>
                <td>{worker.tasks_processed.toLocaleString()}</td>
                <td className="flex gap-2 py-3">
                  <button onClick={() => action(worker.id, "restart")} className="flex items-center gap-2 rounded-md bg-signal px-3 py-2 text-ink">
                    <RotateCcw size={15} />
                    Restart
                  </button>
                  <button onClick={() => action(worker.id, "pause")} className="flex items-center gap-2 rounded-md border border-line px-3 py-2">
                    <Pause size={15} />
                    Pause
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
