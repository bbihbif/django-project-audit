"use client";

import { useEffect, useState } from "react";
import { use } from "react";
import Link from "next/link";
import { RotateCcw } from "lucide-react";
import { LiveLog } from "@/components/LiveLog";
import { ProgressBar } from "@/components/ProgressBar";
import { api, FailedUrl, Job, LogEntry } from "@/services/api";

export default function JobDetailsPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [job, setJob] = useState<Job | null>(null);
  const [failed, setFailed] = useState<FailedUrl[]>([]);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [error, setError] = useState("");

  async function load() {
    try {
      const response = await api.get(`/jobs/${id}`);
      setJob(response.data.job);
      setFailed(response.data.failed_urls);
      setLogs(response.data.logs);
      setError("");
    } catch {
      setError("Job not found. It may have been deleted or the in-memory backend restarted.");
    }
  }

  useEffect(() => {
    load();
    const timer = setInterval(load, 2500);
    return () => clearInterval(timer);
  }, [id]);

  async function retry() {
    await api.post(`/jobs/${id}/retry`);
    load();
  }

  if (!job) return <p className="text-slate-300">{error || "Loading job..."}</p>;

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.35em] text-signal">Job {job.id}</p>
          <h1 className="mt-2 text-4xl font-bold">{job.website_url}</h1>
        </div>
        <Link href={`/results/${job.id}`} className="rounded-md bg-signal px-4 py-2 font-semibold text-ink">
          View Results
        </Link>
      </header>

      <section className="rounded-md border border-line bg-panel p-5">
        <ProgressBar value={job.progress} />
      </section>

      <section className="grid gap-4 md:grid-cols-4">
        <Metric label="Pages Scraped" value={job.pages_scraped} />
        <Metric label="Pages Failed" value={job.pages_failed} />
        <Metric label="Retries" value={job.retries} />
        <Metric label="Workers Active" value={job.workers_active} />
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <LiveLog logs={logs} />
        <div className="rounded-md border border-line bg-panel p-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold">Failed URLs</h2>
            <button onClick={retry} className="flex items-center gap-2 rounded-md bg-signal px-3 py-2 text-sm font-semibold text-ink">
              <RotateCcw size={16} />
              Retry
            </button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-slate-400">
                <tr>
                  <th className="py-2">URL</th>
                  <th>Error</th>
                  <th>Retries</th>
                </tr>
              </thead>
              <tbody>
                {failed.map((row) => (
                  <tr key={row.id} className="border-t border-line">
                    <td className="py-3">{row.url}</td>
                    <td>{row.error}</td>
                    <td>{row.retries}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!failed.length ? <p className="py-6 text-slate-400">No failed URLs right now.</p> : null}
          </div>
        </div>
      </section>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <article className="rounded-md border border-line bg-panel p-5">
      <p className="text-sm text-slate-400">{label}</p>
      <strong className="mt-2 block text-3xl">{value}</strong>
    </article>
  );
}
