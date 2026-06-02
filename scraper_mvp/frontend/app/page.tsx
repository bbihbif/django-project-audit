"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AlertTriangle, Bot, CheckCircle2, Clock, FileText, Loader2 } from "lucide-react";
import { LiveLog } from "@/components/LiveLog";
import { StatCard } from "@/components/StatCard";
import { api, Job, LogEntry } from "@/services/api";
import { useLiveUpdates } from "@/hooks/useLiveUpdates";

type DashboardPayload = {
  stats: Record<string, number>;
  queue: Record<string, number | boolean>;
  logs: LogEntry[];
};

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState<DashboardPayload | null>(null);
  const [jobs, setJobs] = useState<Job[]>([]);
  const live = useLiveUpdates();

  useEffect(() => {
    Promise.all([api.get("/dashboard"), api.get("/jobs")]).then(([dashboardResponse, jobsResponse]) => {
      setDashboard(dashboardResponse.data);
      setJobs(jobsResponse.data);
    });
  }, []);

  const stats = live.logs.length ? live.stats : dashboard?.stats || {};
  const queue = live.logs.length ? live.queue : dashboard?.queue || {};
  const logs = live.logs.length ? live.logs : dashboard?.logs || [];

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.35em] text-signal">Operations Console</p>
          <h1 className="mt-2 text-4xl font-bold">Dashboard</h1>
        </div>
        <div className={`rounded-md border px-3 py-2 text-sm ${live.connected ? "border-signal text-signal" : "border-line text-slate-400"}`}>
          {live.connected ? "Live socket connected" : "Loading live socket"}
        </div>
      </header>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        <StatCard label="Running Jobs" value={stats.running_jobs ?? 0} icon={Loader2} />
        <StatCard label="Completed Jobs" value={stats.completed_jobs ?? 0} icon={CheckCircle2} />
        <StatCard label="Failed Jobs" value={stats.failed_jobs ?? 0} icon={AlertTriangle} />
        <StatCard label="Pages Scraped" value={(stats.total_pages_scraped ?? 0).toLocaleString()} icon={FileText} />
        <StatCard label="Active Workers" value={stats.active_workers ?? 0} icon={Bot} />
      </section>

      <section className="grid gap-6 lg:grid-cols-[360px_1fr]">
        <div className="rounded-md border border-line bg-panel p-5">
          <h2 className="mb-4 text-lg font-semibold">Queue Status</h2>
          <div className="grid gap-3 text-sm">
            <Row label="Queue Length" value={queue.queue_length ?? 0} />
            <Row label="Pending Tasks" value={queue.pending_tasks ?? 0} />
            <Row label="Retries" value={queue.retries ?? 0} />
            <Row label="Paused" value={queue.paused ? "YES" : "NO"} />
          </div>
        </div>
        <LiveLog logs={logs} />
      </section>

      <section className="rounded-md border border-line bg-panel p-5">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold">Recent Jobs</h2>
          <Link href="/jobs/create" className="rounded-md bg-signal px-4 py-2 text-sm font-semibold text-ink">
            Create Job
          </Link>
        </div>
        <div className="grid gap-3">
          {jobs.slice(0, 5).map((job) => (
            <Link key={job.id} href={`/jobs/${job.id}`} className="grid gap-2 rounded-md border border-line bg-ink p-4 md:grid-cols-[1fr_auto_auto] md:items-center">
              <div>
                <p className="font-medium">{job.website_url}</p>
                <p className="text-sm text-slate-400">Job {job.id}</p>
              </div>
              <span className="text-sm text-signal">{job.status}</span>
              <span className="flex items-center gap-2 text-sm text-slate-300">
                <Clock size={15} />
                {job.progress}%
              </span>
            </Link>
          ))}
          {!jobs.length ? <p className="text-slate-400">No jobs yet. Create the first scraping job.</p> : null}
        </div>
      </section>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string | number | boolean }) {
  return (
    <div className="flex justify-between rounded-md bg-ink px-3 py-3">
      <span className="text-slate-400">{label}</span>
      <strong>{String(value)}</strong>
    </div>
  );
}
