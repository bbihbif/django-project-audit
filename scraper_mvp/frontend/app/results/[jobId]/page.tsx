"use client";

import { useEffect, useState } from "react";
import { use } from "react";
import { Download, Search } from "lucide-react";
import { API_BASE, api, ResultRow } from "@/services/api";

export default function ResultsPage({ params }: { params: Promise<{ jobId: string }> }) {
  const { jobId } = use(params);
  const [query, setQuery] = useState("");
  const [rows, setRows] = useState<ResultRow[]>([]);

  useEffect(() => {
    api.get(`/results/${jobId}`, { params: { q: query } }).then((response) => setRows(response.data));
  }, [jobId, query]);

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm uppercase tracking-[0.35em] text-signal">Results</p>
        <h1 className="mt-2 text-4xl font-bold">Job {jobId}</h1>
      </header>

      <section className="rounded-md border border-line bg-panel p-5">
        <div className="mb-4 flex flex-wrap gap-3">
          <label className="relative flex-1">
            <Search className="absolute left-3 top-3 text-slate-400" size={18} />
            <input className="w-full rounded-md border border-line bg-ink py-3 pl-10 pr-3 outline-none focus:border-signal" placeholder="Search products..." value={query} onChange={(e) => setQuery(e.target.value)} />
          </label>
          <a href={`${API_BASE}/results/export/csv?jobId=${jobId}`} className="flex items-center gap-2 rounded-md bg-signal px-4 py-3 font-semibold text-ink">
            <Download size={18} />
            Export CSV
          </a>
          <button onClick={() => downloadJson(rows)} className="rounded-md border border-line px-4 py-3 font-semibold">
            Export JSON
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-slate-400">
              <tr>
                <th className="py-3">Title</th>
                <th>Price</th>
                <th>URL</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id} className="border-t border-line">
                  <td className="py-3">{row.title}</td>
                  <td>{row.price}</td>
                  <td>
                    <a className="text-signal" href={row.url}>
                      link
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!rows.length ? <p className="py-8 text-slate-400">No scraped rows yet.</p> : null}
        </div>
      </section>
    </div>
  );
}

function downloadJson(rows: ResultRow[]) {
  const blob = new Blob([JSON.stringify(rows, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "results.json";
  link.click();
  URL.revokeObjectURL(url);
}
