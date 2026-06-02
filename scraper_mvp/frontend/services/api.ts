import axios from "axios";

export const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:9000";
export const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://127.0.0.1:9000/ws";

export const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
});

export type Job = {
  id: string;
  website_url: string;
  status: "PENDING" | "RUNNING" | "COMPLETED" | "FAILED" | "PAUSED";
  progress: number;
  max_pages: number;
  crawl_depth: number;
  request_delay: number;
  use_proxies: boolean;
  extraction_selectors: string[];
  pages_scraped: number;
  pages_failed: number;
  retries: number;
  workers_active: number;
  created_at: string;
  updated_at: string;
};

export type LogEntry = {
  id: string;
  timestamp: string;
  level: string;
  message: string;
  job_id?: string;
  worker?: string;
};

export type Worker = {
  id: string;
  status: "ACTIVE" | "IDLE" | "PAUSED" | "OFFLINE";
  tasks_processed: number;
  current_job_id?: string;
  last_seen: string;
};

export type FailedUrl = {
  id: string;
  job_id: string;
  url: string;
  error: string;
  retries: number;
};

export type ResultRow = {
  id: string;
  job_id: string;
  title: string;
  price?: string;
  url: string;
  description?: string;
  scraped_at: string;
};
