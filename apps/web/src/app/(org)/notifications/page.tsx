"use client";

import * as React from "react";
import { Bell, Check, Radio } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { useEventStream } from "@/hooks/useEventStream";
import { formatDateTime } from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState, ErrorPanel } from "@/components/feedback/StatePanels";
import { Skeleton } from "@/components/feedback/Skeleton";
import { useToast } from "@/components/feedback/Toast";

interface NotificationItem {
  id: string;
  title: string;
  body: string | null;
  category: string;
  is_read: boolean;
  created_at: string;
}

export default function NotificationsPage() {
  const { pushToast } = useToast();
  const [items, setItems] = React.useState<NotificationItem[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [inAppEnabled, setInAppEnabled] = React.useState(true);
  const [emailEnabled, setEmailEnabled] = React.useState(true);
  const [digestEnabled, setDigestEnabled] = React.useState(false);
  const [savingPrefs, setSavingPrefs] = React.useState(false);

  const load = React.useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<NotificationItem[] | { items: NotificationItem[] }>(
        "/api/v1/notifications",
      );
      setItems(Array.isArray(res) ? res : res.items ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load notifications.");
    } finally {
      setLoading(false);
    }
  }, []);

  React.useEffect(() => {
    void load();
  }, [load]);

  const { connected: sseConnected } = useEventStream(true, () => {
    void load();
  });

  const markRead = async (id: string) => {
    try {
      await apiFetch(`/api/v1/notifications/${id}/read`, { method: "POST" });
      setItems((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Failed",
        description: err instanceof Error ? err.message : "Could not mark notification read.",
      });
    }
  };

  const savePrefs = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingPrefs(true);
    try {
      await apiFetch("/api/v1/notifications/preferences", {
        method: "PUT",
        body: {
          in_app_enabled: inAppEnabled,
          email_enabled: emailEnabled,
          daily_digest_enabled: digestEnabled,
          push_enabled: false,
        },
      });
      pushToast({ tone: "success", title: "Preferences saved" });
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Save failed",
        description: err instanceof Error ? err.message : "Unable to update preferences.",
      });
    } finally {
      setSavingPrefs(false);
    }
  };

  return (
    <div className="space-y-4">
      <PageHeader
        title="Notifications"
        description="Operational alerts, AI review prompts, and delivery preferences."
        actions={
          <Badge tone={sseConnected ? "success" : "neutral"} icon={<Radio className="h-3 w-3" />}>
            {sseConnected ? "Live SSE connected" : "SSE standby"}
          </Badge>
        }
      />

      {error && <ErrorPanel message={error} onRetry={() => void load()} />}

      <div className="grid gap-3 lg:grid-cols-12">
        <div className="lg:col-span-8">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-1.5">
                <Bell className="h-4 w-4 text-[var(--dn-color-sidebar)]" />
                Inbox
              </CardTitle>
            </CardHeader>
            {loading ? (
              <div className="space-y-2">
                <Skeleton className="h-12 w-full" />
                <Skeleton className="h-12 w-full" />
              </div>
            ) : items.length === 0 ? (
              <EmptyState
                title="All caught up"
                description="No notifications in this organization yet."
              />
            ) : (
              <ul className="divide-y divide-[var(--dn-color-divider)]">
                {items.map((n) => (
                  <li key={n.id} className="flex items-start justify-between gap-3 py-3 first:pt-0 last:pb-0">
                    <div>
                      <div className="flex items-center gap-2">
                        <Badge tone={n.is_read ? "neutral" : "primary"}>{n.category}</Badge>
                        <span className="text-[13px] font-medium text-[var(--dn-color-text-strong)]">
                          {n.title}
                        </span>
                      </div>
                      {n.body && (
                        <p className="mt-1 text-[12px] text-[var(--dn-color-text-secondary)]">
                          {n.body}
                        </p>
                      )}
                      <p className="dn-tabular mt-1 text-[11px] text-[var(--dn-color-text-secondary)]">
                        {formatDateTime(n.created_at)}
                      </p>
                    </div>
                    {!n.is_read && (
                      <Button
                        size="sm"
                        variant="secondary"
                        leftIcon={<Check className="h-3.5 w-3.5" />}
                        onClick={() => void markRead(n.id)}
                      >
                        Mark read
                      </Button>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>

        <div className="lg:col-span-4">
          <Card>
            <CardHeader>
              <div>
                <CardTitle>Delivery Preferences</CardTitle>
                <CardDescription>Push notifications are currently disabled</CardDescription>
              </div>
            </CardHeader>
            <form onSubmit={savePrefs} className="space-y-3 text-[13px]">
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={inAppEnabled}
                  onChange={(e) => setInAppEnabled(e.target.checked)}
                />
                <span>In-app notifications</span>
              </label>
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={emailEnabled}
                  onChange={(e) => setEmailEnabled(e.target.checked)}
                />
                <span>Transactional email alerts</span>
              </label>
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={digestEnabled}
                  onChange={(e) => setDigestEnabled(e.target.checked)}
                />
                <span>Daily summary digest</span>
              </label>
              <Button type="submit" size="sm" loading={savingPrefs}>
                Save preferences
              </Button>
            </form>
          </Card>
        </div>
      </div>
    </div>
  );
}
