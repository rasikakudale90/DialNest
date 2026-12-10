"use client";

import * as React from "react";
import Link from "next/link";
import {
  ArrowUpRight,
  CheckSquare,
  GitBranch,
  IndianRupee,
  Info,
  PhoneCall,
  RefreshCw,
  Target,
} from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { AnalyticsSummary, Lead, Opportunity, Task } from "@/lib/api/crm-types";
import { PaginatedResponse } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import {
  formatDateTime,
  formatDurationSeconds,
  formatInrMinor,
} from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { MetricCard } from "@/components/data-display/MetricCard";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { SvgPerformanceChart } from "@/components/data-display/SvgPerformanceChart";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState, ErrorPanel } from "@/components/feedback/StatePanels";
import { Skeleton } from "@/components/feedback/Skeleton";

type PeriodPreset = "7d" | "30d" | "all";

export default function DashboardPage() {
  const { activeOrganization, activeContext, hasPermission } = useAuth();
  const canAnalytics = hasPermission("analytics:read");
  const canCrm = hasPermission("crm:read");

  const [period, setPeriod] = React.useState<PeriodPreset>("30d");
  const [summary, setSummary] = React.useState<AnalyticsSummary | null>(null);
  const [summaryError, setSummaryError] = React.useState<string | null>(null);
  const [summaryLoading, setSummaryLoading] = React.useState(canAnalytics);

  const [leads, setLeads] = React.useState<Lead[]>([]);
  const [leadsError, setLeadsError] = React.useState<string | null>(null);
  const [leadsLoading, setLeadsLoading] = React.useState(canCrm);

  const [deals, setDeals] = React.useState<Opportunity[]>([]);
  const [dealsLoading, setDealsLoading] = React.useState(canCrm);

  const [tasks, setTasks] = React.useState<Task[]>([]);
  const [tasksError, setTasksError] = React.useState<string | null>(null);
  const [tasksLoading, setTasksLoading] = React.useState(canCrm);

  const loadDashboard = React.useCallback(async () => {
    if (canAnalytics) {
      setSummaryLoading(true);
      setSummaryError(null);
      const params = new URLSearchParams();
      if (period !== "all") {
        const days = period === "7d" ? 7 : 30;
        const fromDt = new Date(Date.now() - days * 86_400_000).toISOString();
        params.set("from_dt", fromDt);
      }
      const qs = params.toString();
      apiFetch<AnalyticsSummary>(`/api/v1/analytics/summary${qs ? `?${qs}` : ""}`)
        .then(setSummary)
        .catch((err) => setSummaryError(err instanceof Error ? err.message : "Analytics unavailable"))
        .finally(() => setSummaryLoading(false));
    }

    if (canCrm) {
      setLeadsLoading(true);
      setLeadsError(null);
      apiFetch<PaginatedResponse<Lead>>("/api/v1/crm/leads?limit=5&offset=0")
        .then((res) => setLeads(res.items))
        .catch((err) => setLeadsError(err instanceof Error ? err.message : "Failed to load leads"))
        .finally(() => setLeadsLoading(false));

      setDealsLoading(true);
      apiFetch<PaginatedResponse<Opportunity>>("/api/v1/crm/opportunities?limit=5&offset=0")
        .then((res) => setDeals(res.items))
        .catch(() => setDeals([]))
        .finally(() => setDealsLoading(false));

      setTasksLoading(true);
      setTasksError(null);
      apiFetch<PaginatedResponse<Task>>("/api/v1/crm/tasks?limit=5&offset=0")
        .then((res) => setTasks(res.items))
        .catch((err) => setTasksError(err instanceof Error ? err.message : "Failed to load tasks"))
        .finally(() => setTasksLoading(false));
    }
  }, [canAnalytics, canCrm, period]);

  React.useEffect(() => {
    void loadDashboard();
  }, [loadDashboard, activeOrganization?.id]);

  const totalPipelineMinor = React.useMemo(() => {
    if (!summary) return null;
    return Object.values(summary.pipeline.by_stage).reduce(
      (acc, s) => acc + (s.amount_minor ?? 0),
      0,
    );
  }, [summary]);

  const stageEntries = React.useMemo(() => {
    if (!summary) return [];
    return Object.entries(summary.pipeline.by_stage);
  }, [summary]);

  const chartPoints = React.useMemo(() => {
    if (stageEntries.length > 0) {
      return stageEntries.map(([name, bucket]) => ({
        label: name,
        primary: Math.round((bucket.amount_minor || 0) / 100),
        secondary: bucket.count,
      }));
    }
    if (summary) {
      return [
        { label: "Total Calls", primary: summary.calls_and_recordings.total_calls },
        { label: "Connected", primary: summary.calls_and_recordings.connected_calls },
        { label: "Recordings", primary: summary.calls_and_recordings.recordings_total },
        { label: "AI Done", primary: summary.calls_and_recordings.recordings_completed },
      ];
    }
    return [];
  }, [stageEntries, summary]);

  const leadColumns: DataTableColumn<Lead>[] = [
    {
      key: "name",
      header: "Lead",
      render: (r) => (
        <Link
          href={`/crm/leads/${r.id}`}
          className="font-medium text-[var(--dn-color-text-strong)] hover:text-[var(--dn-color-primary)]"
        >
          {r.full_name}
        </Link>
      ),
    },
    {
      key: "phone",
      header: "Phone",
      render: (r) => (
        <span className="dn-tabular text-[var(--dn-color-text-secondary)]">
          {r.normalized_phone || r.phone || "—"}
        </span>
      ),
    },
    {
      key: "disposition",
      header: "Disposition",
      render: (r) => <Badge tone="neutral">{r.disposition || "New"}</Badge>,
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Workspace Overview"
        description={
          activeContext
            ? `${activeOrganization?.name ?? "Organization"} · Scope: ${activeContext.effective_scope}`
            : "Real-time summary across your authorized scope."
        }
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Dashboard date range"
              value={period}
              onChange={(e) => setPeriod(e.target.value as PeriodPreset)}
              className="h-8 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-2.5 text-[12px] font-medium text-[var(--dn-color-text-strong)]"
            >
              <option value="7d">Last 7 days</option>
              <option value="30d">Last 30 days</option>
              <option value="all">All time</option>
            </select>
            <Button
              size="sm"
              variant="secondary"
              leftIcon={<RefreshCw className="h-3.5 w-3.5" />}
              onClick={() => void loadDashboard()}
            >
              Refresh
            </Button>
          </div>
        }
      />

      {summaryError && <ErrorPanel title="Analytics partial failure" message={summaryError} />}

      {/* KPI Row */}
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Open Pipeline Value"
          value={
            canAnalytics
              ? totalPipelineMinor !== null
                ? formatInrMinor(totalPipelineMinor)
                : null
              : null
          }
          unavailableLabel={canAnalytics ? "No data" : "No analytics access"}
          context={summary ? `${summary.pipeline.total_deals} active deals` : undefined}
          icon={<IndianRupee className="h-4 w-4" />}
          loading={summaryLoading}
        />
        <MetricCard
          label="Calls & Connected"
          value={summary ? summary.calls_and_recordings.total_calls : null}
          unavailableLabel={canAnalytics ? "Unavailable" : "Restricted"}
          context={
            summary ? `${summary.calls_and_recordings.connected_calls} connected` : undefined
          }
          badgeText={
            summary
              ? summary.calls_and_recordings.talk_time_status === "measured"
                ? formatDurationSeconds(summary.calls_and_recordings.total_talk_seconds)
                : "Talk time unavailable"
              : undefined
          }
          badgeTone={
            summary?.calls_and_recordings.talk_time_status === "measured" ? "info" : "neutral"
          }
          icon={<PhoneCall className="h-4 w-4" />}
          loading={summaryLoading}
        />
        <MetricCard
          label="AI Recording Health"
          value={
            summary
              ? `${summary.calls_and_recordings.recordings_completed}/${summary.calls_and_recordings.recordings_total}`
              : null
          }
          context={
            summary && summary.calls_and_recordings.recordings_failed > 0
              ? `${summary.calls_and_recordings.recordings_failed} failed needing retry`
              : "Completed / Total"
          }
          badgeTone={
            summary && summary.calls_and_recordings.recordings_failed > 0 ? "warning" : "success"
          }
          icon={<GitBranch className="h-4 w-4" />}
          loading={summaryLoading}
        />
        <MetricCard
          label="Overdue Follow-ups"
          value={summary ? summary.tasks.overdue_tasks : null}
          context={
            summary
              ? `${summary.tasks.open_tasks ?? 0} open · ${summary.tasks.completed_tasks ?? 0} done`
              : undefined
          }
          badgeTone={summary && summary.tasks.overdue_tasks > 0 ? "danger" : "success"}
          icon={<CheckSquare className="h-4 w-4" />}
          loading={summaryLoading}
        />
      </div>

      {/* Main 8+4 Grid */}
      <div className="grid gap-3 lg:grid-cols-12">
        <div className="space-y-3 lg:col-span-8">
          <Card>
            <CardHeader>
              <div>
                <CardTitle>
                  {stageEntries.length > 0 ? "Pipeline Value & Stage Distribution" : "Call & Recording Activity"}
                </CardTitle>
                <CardDescription>
                  Live authorized metrics
                  {summary ? ` · Updated ${formatDateTime(summary.freshness_utc)}` : ""}
                </CardDescription>
              </div>
              <Link
                href="/crm/deals"
                className="inline-flex items-center gap-1 text-[12px] font-medium text-[var(--dn-color-primary)] hover:underline"
              >
                Open pipeline
                <ArrowUpRight className="h-3.5 w-3.5" />
              </Link>
            </CardHeader>

            {summaryLoading ? (
              <Skeleton className="h-[176px] w-full" />
            ) : (
              <SvgPerformanceChart
                points={chartPoints}
                primaryLabel={stageEntries.length > 0 ? "Stage Value (INR)" : "Volume"}
                secondaryLabel={stageEntries.length > 0 ? "Deal Count" : undefined}
              />
            )}
          </Card>

          <div className="grid gap-3 md:grid-cols-2">
            {/* Hot Opportunities */}
            <Card>
              <CardHeader>
                <div>
                  <CardTitle>Active Opportunities</CardTitle>
                  <CardDescription>Top pipeline deals</CardDescription>
                </div>
                <Link
                  href="/crm/deals"
                  className="text-[12px] font-medium text-[var(--dn-color-primary)] hover:underline"
                >
                  All deals
                </Link>
              </CardHeader>
              {dealsLoading ? (
                <Skeleton className="h-24 w-full" />
              ) : deals.length === 0 ? (
                <EmptyState
                  title="No active deals"
                  description="Convert a lead or create a deal in Pipeline."
                />
              ) : (
                <ul className="divide-y divide-[var(--dn-color-divider)]">
                  {deals.map((d) => (
                    <li key={d.id} className="flex items-center justify-between py-2 first:pt-0 last:pb-0">
                      <Link
                        href={`/crm/records/opportunity/${d.id}`}
                        className="truncate text-[12.5px] font-medium text-[var(--dn-color-text-strong)] hover:text-[var(--dn-color-primary)]"
                      >
                        {d.title}
                      </Link>
                      <span className="dn-tabular text-[12.5px] font-semibold text-[var(--dn-color-primary)]">
                        {formatInrMinor(d.amount_minor, d.currency_code)}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </Card>

            {/* Recent Leads */}
            <div>
              <div className="mb-2 flex items-center justify-between">
                <h2 className="flex items-center gap-1.5 text-[14px] font-semibold text-[var(--dn-color-text-strong)]">
                  <Target className="h-4 w-4 text-[var(--dn-color-sidebar)]" />
                  Recent Leads
                </h2>
                <Link
                  href="/crm/leads"
                  className="text-[12px] font-medium text-[var(--dn-color-primary)] hover:underline"
                >
                  View all
                </Link>
              </div>
              <DataTable
                columns={leadColumns}
                rows={leads}
                rowKey={(r) => r.id}
                loading={leadsLoading}
                error={leadsError}
                emptyTitle="No leads yet"
                emptyDescription="Add your first lead from Leads."
              />
            </div>
          </div>
        </div>

        {/* Right Rail */}
        <div className="space-y-3 lg:col-span-4">
          <Card>
            <CardHeader>
              <div>
                <CardTitle>Follow-up Tasks</CardTitle>
                <CardDescription>Upcoming and active assignments</CardDescription>
              </div>
              <Link
                href="/tasks"
                className="text-[12px] font-medium text-[var(--dn-color-primary)] hover:underline"
              >
                All tasks
              </Link>
            </CardHeader>

            {tasksLoading ? (
              <div className="space-y-2">
                <Skeleton className="h-10 w-full" />
                <Skeleton className="h-10 w-full" />
              </div>
            ) : tasksError ? (
              <ErrorPanel message={tasksError} />
            ) : tasks.length === 0 ? (
              <EmptyState
                title="No tasks scheduled"
                description="Follow-up tasks created from calls or CRM records appear here."
              />
            ) : (
              <ul className="divide-y divide-[var(--dn-color-divider)]">
                {tasks.map((task) => (
                  <li key={task.id} className="py-2.5 first:pt-0 last:pb-0">
                    <div className="flex items-start justify-between gap-2">
                      <p className="text-[12.5px] font-medium text-[var(--dn-color-text-strong)]">
                        {task.title}
                      </p>
                      <Badge
                        tone={
                          task.status === "completed"
                            ? "success"
                            : task.priority === "high"
                              ? "warning"
                              : "neutral"
                        }
                      >
                        {task.status}
                      </Badge>
                    </div>
                    <p className="dn-tabular mt-0.5 text-[11px] text-[var(--dn-color-text-secondary)]">
                      Due: {formatDateTime(task.due_at)}
                    </p>
                  </li>
                ))}
              </ul>
            )}
          </Card>

          <Card className="bg-[var(--dn-palette-canvas)]">
            <div className="flex items-start gap-2">
              <Info className="mt-0.5 h-4 w-4 shrink-0 text-[var(--dn-color-info)]" />
              <div className="space-y-1 text-[11.5px] text-[var(--dn-color-text-secondary)]">
                <p className="font-semibold text-[var(--dn-color-text-strong)]">
                  Metric Integrity
                </p>
                <p>
                  Talk time is marked <strong>Unavailable</strong> when calls lack duration metadata
                  — never fabricated as 0.
                </p>
              </div>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
