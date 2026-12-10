"use client";

import * as React from "react";
import { API_BASE_URL } from "@/lib/api/client";
import { getAccessToken, getActiveOrganizationId } from "@/lib/auth/session-store";

export interface StreamEvent {
  event: string;
  data: string;
}

export function useEventStream(
  enabled: boolean,
  onEvent: (ev: StreamEvent) => void,
): { connected: boolean } {
  const [connected, setConnected] = React.useState(false);
  const onEventRef = React.useRef(onEvent);
  onEventRef.current = onEvent;

  React.useEffect(() => {
    if (!enabled || typeof window === "undefined") {
      setConnected(false);
      return;
    }

    const token = getAccessToken();
    const orgId = getActiveOrganizationId();
    if (!token || !orgId) {
      setConnected(false);
      return;
    }

    const controller = new AbortController();

    async function connect() {
      try {
        const res = await fetch(`${API_BASE_URL}/api/v1/events/stream`, {
          headers: {
            Authorization: `Bearer ${token}`,
            "X-Organization-Id": orgId!,
            Accept: "text/event-stream",
          },
          signal: controller.signal,
        });
        if (!res.ok || !res.body) {
          setConnected(false);
          return;
        }
        setConnected(true);
        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });
          const frames = buffer.split("\n\n");
          buffer = frames.pop() ?? "";
          for (const frame of frames) {
            let eventName = "message";
            const dataLines: string[] = [];
            for (const line of frame.split("\n")) {
              if (line.startsWith("event:")) {
                eventName = line.slice(6).trim();
              } else if (line.startsWith("data:")) {
                dataLines.push(line.slice(5).trim());
              }
            }
            if (dataLines.length > 0) {
              onEventRef.current({ event: eventName, data: dataLines.join("\n") });
            }
          }
        }
      } catch {
        setConnected(false);
      }
    }

    void connect();
    return () => {
      controller.abort();
      setConnected(false);
    };
  }, [enabled]);

  return { connected };
}
