"use client";

import * as React from "react";
import { Download, RefreshCw } from "lucide-react";
import { apiDownload, apiFetch } from "@/lib/api/client";
import { AnalyticsSummary } from "@/lib/api/crm-types";
import { useAuth } from "@/lib/auth/AuthContext";
import {
  formatDateTime,
  formatDurationSeconds,
  formatInrMinor,
} from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { MetricCard } from "@/components/data-display/MetricCard";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { EmptyState, ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";

export default function AnalyticsPage() {
  const { hasPermission } = useAuth();
  const canRead = hasPermission("analytics:read");
  const canExport = hasPermission("analytics:export");

  const [fromDate, setFromDate] = React.useState("");
  const [toDate, setToDate] = React.useState("");
  const [summary, setSummary] = React.useState<AnalyticsSummary | null>(null);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const load = React.useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams();
      if (fromDate) params.set("from_dt", new Date(`${fromDate}T00:00:00Z`).toISOString());
      if (toDate) params.set("to_dt", new Date(`${toDate}T23:59:59Z`).toISOString());
      const qs = params.toString();
      const res = await apiFetch<AnalyticsSummary>(
        `/api/v1/analytics/summary${qs ? `?${qs}` : ""}`,
      );
      setSummary(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load analytics.");
    } finally {
      setLoading(false);
    }
  }, [canRead, fromDate, toDate]);

  React.useEffect(() => {
    void load();
  }, [load]);

  if (!canRead) return <PermissionDenied />;

  const stageEntries = summary ? Object.entries(summary.pipeline.by_stage) : [];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Analytics & Reports"
        description="Role-scoped metrics distinguishing measured values from unavailable metadata."
        actions={
          <div className="flex flex-wrap gap-2">
            <Button
              size="sm"
              variant="secondary"
              leftIcon={<RefreshCw className="h-3.5 w-3.5" />}
              onClick={() => void load()}
            >
              Refresh
            </Button>
            {canExport && (
              <Button
                size="sm"
                leftIcon={<Download className="h-3.5 w-3.5" />}
                onClick={() => void apiDownload("/api/v1/analytics/export", "dialnest-analytics-calls.csv")}
              >
                Export CSV
              </Button>
            )}
          </div>
        }
      />

      <Card>
        <div className="grid items-end gap-3 sm:grid-cols-3">
          <Input
            label="From date"
            type="date"
            value={fromDate}
            onChange={(e) => setFromDate(e.target.value)}
          />
          <Input
            label="To date"
            type="date"
            value={toDate}
            onChange={(e) => setToDate(e.target.value)}
          />
          <Button variant="secondary" onClick={() => void load()}>
            Apply date range
          </Button>
        </div>
      </Card>

      {error && <ErrorPanel message={error} onRetry={() => void load()} />}

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard
          label="Total Calls"
          value={summary?.calls_and_recordings.total_calls}
          context={
            summary
              ? `${summary.calls_and_recordings.connected_calls} connected`
              : undefined
          }
          loading={loading}
        />
        <MetricCard
          label="Talk Time"
          value={
            summary?.calls_and_recordings.talk_time_status === "measured"
              ? formatDurationSeconds(summary.calls_and_recordings.total_talk_seconds)
              : null
          }
          unavailableLabel="Unavailable (no duration metadata)"
          badgeText={summary?.calls_and_recordings.talk_time_status}
          badgeTone={summary?.calls_and_recordings.talk_time_status === "measured" ? "success" : "neutral"}
          loading={loading}
        />
        <MetricCard
          label="Calls Without Recording"
          value={summary?.calls_and_recordings.calls_without_recording}
          context="Does not imply rep inactivity"
          loading={loading}
        />
        <MetricCard
          label="Pipeline Deals"
          value={summary?.pipeline.total_deals}
          context={summary ? `Freshness: ${formatDateTime(summary.freshness_utc)}` : undefined}
          loading={loading}
        />
      </div>

      <Card>
        <CardHeader>
          <div>
            <CardTitle>Pipeline Stage Breakdown</CardTitle>
            <CardDescription>Scoped to your effective visibility ({summary?.scope ?? "—"})</CardDescription>
          </div>
        </CardHeader>
        {stageEntries.length === 0 ? (
          <EmptyState
            title="Insufficient pipeline data"
            description="Deals in your authorized scope will appear here."
          />
        ) : (
          <div className="divide-y divide-[var(--dn-color-divider)]">
            {stageEntries.map(([name, bucket]) => (
              <div key={name} className="flex items-center justify-between py-2.5 text-[13px]">
                <span className="font-medium text-[var(--dn-color-text-strong)]">{name}</span>
                <span className="dn-tabular text-[var(--dn-color-text-secondary)]">
                  {bucket.count} deals · {formatInrMinor(bucket.amount_minor)}
                </span>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
