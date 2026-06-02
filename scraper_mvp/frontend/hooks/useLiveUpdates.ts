"use client";

import { useEffect, useState } from "react";
import { LogEntry, WS_URL, Worker } from "@/services/api";

type LiveState = {
  connected: boolean;
  logs: LogEntry[];
  stats: Record<string, number>;
  queue: Record<string, number | boolean>;
  workers: Worker[];
};

export function useLiveUpdates() {
  const [live, setLive] = useState<LiveState>({
    connected: false,
    logs: [],
    stats: {},
    queue: {},
    workers: [],
  });

  useEffect(() => {
    const socket = new WebSocket(WS_URL);

    socket.onopen = () => setLive((current) => ({ ...current, connected: true }));
    socket.onclose = () => setLive((current) => ({ ...current, connected: false }));
    socket.onmessage = (message) => {
      const payload = JSON.parse(message.data);
      if (payload.event === "dashboard_updated") {
        setLive({
          connected: true,
          logs: payload.logs,
          stats: payload.stats,
          queue: payload.queue,
          workers: payload.workers,
        });
      }
    };

    return () => socket.close();
  }, []);

  return live;
}
