"use client";

import { useEffect, useState } from "react";
import { api } from "@/services/api";

type Settings = {
  global_delay: number;
  max_retries: number;
  timeout_duration: number;
  proxy_rotation: boolean;
  proxies: string[];
};

export default function AdminPage() {
  const [settings, setSettings] = useState<Settings | null>(null);
  const [proxy, setProxy] = useState("");

  async function load() {
    const response = await api.get("/admin/settings");
    setSettings(response.data);
  }

  useEffect(() => {
    load();
  }, []);

  async function queue(action: "pause" | "resume" | "clear") {
    await api.post(`/admin/queue/${action}`);
  }

  async function save() {
    if (!settings) return;
    await api.patch("/admin/settings", settings);
  }

  async function addProxy() {
    if (!proxy) return;
    const response = await api.post("/admin/proxies", { proxy });
    setSettings(response.data);
    setProxy("");
  }

  if (!settings) return <p>Loading settings...</p>;

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm uppercase tracking-[0.35em] text-signal">Controls</p>
        <h1 className="mt-2 text-4xl font-bold">Admin Settings</h1>
      </header>

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-md border border-line bg-panel p-5">
          <h2 className="mb-4 text-lg font-semibold">Queue Controls</h2>
          <div className="flex flex-wrap gap-3">
            <button onClick={() => queue("pause")} className="rounded-md border border-line px-4 py-3">Pause Queue</button>
            <button onClick={() => queue("resume")} className="rounded-md bg-signal px-4 py-3 font-semibold text-ink">Resume Queue</button>
            <button onClick={() => queue("clear")} className="rounded-md bg-danger px-4 py-3 font-semibold">Clear Queue</button>
          </div>
        </div>

        <div className="rounded-md border border-line bg-panel p-5">
          <h2 className="mb-4 text-lg font-semibold">Scraper Controls</h2>
          <div className="grid gap-4 md:grid-cols-3">
            <NumberField label="Global Delay" value={settings.global_delay} onChange={(value) => setSettings({ ...settings, global_delay: value })} />
            <NumberField label="Max Retries" value={settings.max_retries} onChange={(value) => setSettings({ ...settings, max_retries: value })} />
            <NumberField label="Timeout" value={settings.timeout_duration} onChange={(value) => setSettings({ ...settings, timeout_duration: value })} />
          </div>
          <label className="mt-4 flex items-center gap-3">
            <input type="checkbox" checked={settings.proxy_rotation} onChange={(e) => setSettings({ ...settings, proxy_rotation: e.target.checked })} />
            Enable Rotation
          </label>
          <button onClick={save} className="mt-5 rounded-md bg-signal px-4 py-3 font-semibold text-ink">Save Settings</button>
        </div>
      </section>

      <section className="rounded-md border border-line bg-panel p-5">
        <h2 className="mb-4 text-lg font-semibold">Proxy Controls</h2>
        <div className="mb-4 flex gap-3">
          <input className="flex-1 rounded-md border border-line bg-ink px-4 py-3 outline-none focus:border-signal" value={proxy} onChange={(e) => setProxy(e.target.value)} placeholder="http://proxy.example:8080" />
          <button onClick={addProxy} className="rounded-md bg-signal px-4 py-3 font-semibold text-ink">Add Proxy</button>
        </div>
        <div className="grid gap-2">
          {settings.proxies.map((item) => (
            <div key={item} className="flex justify-between rounded-md bg-ink px-4 py-3 text-sm">
              <span>{item}</span>
              <button className="text-danger">Remove</button>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function NumberField({ label, value, onChange }: { label: string; value: number; onChange: (value: number) => void }) {
  return (
    <label>
      <span className="mb-2 block text-sm text-slate-400">{label}</span>
      <input className="w-full rounded-md border border-line bg-ink px-4 py-3 outline-none focus:border-signal" type="number" value={value} onChange={(event) => onChange(Number(event.target.value))} />
    </label>
  );
}
