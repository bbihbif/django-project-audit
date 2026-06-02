"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Play } from "lucide-react";
import { api } from "@/services/api";

export default function CreateJobPage() {
  const router = useRouter();
  const [form, setForm] = useState({
    website_url: "https://example.com",
    max_pages: 500,
    crawl_depth: 2,
    request_delay: 1,
    use_proxies: true,
    extraction_selectors: "title, price, description",
  });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const response = await api.post("/jobs/create", {
        ...form,
        extraction_selectors: form.extraction_selectors.split(",").map((item) => item.trim()).filter(Boolean),
      });
      router.push(`/jobs/${response.data.id}`);
    } catch {
      setError("The scraping control API is temporarily unavailable. Please try again from the portfolio console.");
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <header>
        <p className="text-sm uppercase tracking-[0.35em] text-signal">New Scrape</p>
        <h1 className="mt-2 text-4xl font-bold">Create Scraping Job</h1>
      </header>

      <form onSubmit={submit} className="rounded-md border border-line bg-panel p-6 shadow-glow">
        <Field label="Website URL">
          <input className="input" value={form.website_url} onChange={(e) => setForm({ ...form, website_url: e.target.value })} />
        </Field>
        <div className="grid gap-4 md:grid-cols-3">
          <Field label="Max Pages">
            <input className="input" type="number" value={form.max_pages} onChange={(e) => setForm({ ...form, max_pages: Number(e.target.value) })} />
          </Field>
          <Field label="Crawl Depth">
            <input className="input" type="number" value={form.crawl_depth} onChange={(e) => setForm({ ...form, crawl_depth: Number(e.target.value) })} />
          </Field>
          <Field label="Request Delay">
            <input className="input" type="number" step="0.1" value={form.request_delay} onChange={(e) => setForm({ ...form, request_delay: Number(e.target.value) })} />
          </Field>
        </div>
        <Field label="Extraction Selectors">
          <textarea className="input min-h-24" value={form.extraction_selectors} onChange={(e) => setForm({ ...form, extraction_selectors: e.target.value })} />
        </Field>
        <label className="mb-5 flex items-center gap-3 rounded-md border border-line bg-ink p-4">
          <input type="checkbox" checked={form.use_proxies} onChange={(e) => setForm({ ...form, use_proxies: e.target.checked })} />
          <span>Enable Proxy Rotation</span>
        </label>
        {error ? <div className="mb-5 rounded-md border border-danger/40 bg-danger/10 p-3 text-sm text-red-200">{error}</div> : null}
        <button disabled={busy} className="flex w-full items-center justify-center gap-2 rounded-md bg-signal px-5 py-3 font-semibold text-ink">
          <Play size={18} />
          {busy ? "Dispatching..." : "Start Scraping"}
        </button>
      </form>
      <style jsx>{`
        .input {
          width: 100%;
          border-radius: 0.375rem;
          border: 1px solid #24344f;
          background: #08111f;
          padding: 0.85rem 1rem;
          color: white;
          outline: none;
        }
        .input:focus {
          border-color: #28d7a0;
        }
      `}</style>
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="mb-5 block">
      <span className="mb-2 block text-sm text-slate-400">{label}</span>
      {children}
    </label>
  );
}
