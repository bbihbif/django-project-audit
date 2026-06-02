"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Activity, Bot, Database, Gauge, PlusCircle, Settings, Table2 } from "lucide-react";

const navItems = [
  { href: "/", label: "Dashboard", icon: Gauge },
  { href: "/jobs/create", label: "Create Job", icon: PlusCircle },
  { href: "/workers", label: "Workers", icon: Bot },
  { href: "/admin", label: "Admin", icon: Settings },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="min-h-screen">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-line bg-ink/85 p-5 backdrop-blur xl:block">
        <div className="mb-8 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-md bg-signal text-ink">
            <Activity size={22} />
          </div>
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.3em] text-signal">Scraper</p>
            <h1 className="text-lg font-bold">Command Center</h1>
          </div>
        </div>
        <nav className="grid gap-2">
          {navItems.map((item) => {
            const active = pathname === item.href;
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 rounded-md px-3 py-3 text-sm transition ${
                  active ? "bg-signal text-ink" : "text-slate-300 hover:bg-panel hover:text-white"
                }`}
              >
                <Icon size={18} />
                {item.label}
              </Link>
            );
          })}
        </nav>
        <div className="mt-8 rounded-md border border-line bg-panel p-4 text-sm text-slate-300">
          <Database className="mb-3 text-signal" size={20} />
          Frontend shows things. Backend does things.
        </div>
      </aside>
      <main className="xl:pl-64">
        <div className="mx-auto min-h-screen max-w-7xl px-4 py-5 sm:px-6 lg:px-8">
          <div className="mb-5 flex flex-wrap gap-2 xl:hidden">
            {navItems.map((item) => (
              <Link key={item.href} href={item.href} className="rounded-md border border-line bg-panel px-3 py-2 text-sm">
                {item.label}
              </Link>
            ))}
            <Link href="/results/demo" className="rounded-md border border-line bg-panel px-3 py-2 text-sm">
              <Table2 size={14} className="mr-1 inline" />
              Results
            </Link>
          </div>
          {children}
        </div>
      </main>
    </div>
  );
}
