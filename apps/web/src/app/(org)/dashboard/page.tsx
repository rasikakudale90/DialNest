"use client";

import * as React from "react";
import Link from "next/link";
import {
  ArrowUpRight,
  CheckSquare,
  GitBranch,
  IndianRupee,
  PhoneCall,
  RefreshCw,
  Target,
} from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { AnalyticsSummary, Lead, Task } from "@/lib/api/crm-types";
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
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState, ErrorPanel } from "@/components/feedback/StatePanels";
import { Skeleton } from "@/components/feedback/Skeleton";

export default function DashboardPage() {
  const { activeOrganization, activeContext, hasPermission } = useAuth();
  const canAnalytics = hasPermission("analytics:read");
  const canCrm = hasPermission("crm:read");

  const [summary, setSummary] = React.useState<AnalyticsSummary | null>(null);
  const [summaryError, setSummaryError] = React.useState<string | null>(null);
  const [summaryLoading, setSummaryLoading] = React.useState(canAnalytics);

  const [leads, setLeads] = React.useState<Lead[]>([]);
  const [leadsError, setLeadsError] = React.useState<string | null>(null);
  const [leadsLoading, setLeadsLoading] = React.useState(canCrm);

  const [tasks, setTasks] = React.useState<Task[]>([]);
  const [tasksError, setTasksError] = React.useState<string | null>(null);
  const [tasksLoading, setTasksLoading] = React.useState(canCrm);

  const loadDashboard = React.useCallback(async () => {
    if (canAnalytics) {
      setSummaryLoading(true);
      setSummaryError(null);
      apiFetch<AnalyticsSummary>("/api/v1/analytics/summary")
        .then(setSummary)
        .catch((err) => setSummaryError(err instanceof Error ? err.message : "Analytics unavailable"))
        .finally(() => setSummaryLoading(false));
    }

    if (canCrm) {
      setLeadsLoading(true);
      setLeadsError(null);
      apiFetch<PaginatedResponse<Lead>>("/api/v1/crm/leads?limit=6&offset=0")
        .then((res) => setLeads(res.items))
        .catch((err) => setLeadsError(err instanceof Error ? err.message : "Failed to load leads"))
        .finally(() => setLeadsLoading(false));

      setTasksLoading(true);
      setTasksError(null);
      apiFetch<PaginatedResponse<Task>>("/api/v1/crm/tasks?limit=6&offset=0")
        .then((res) => setTasks(res.items))
        .catch((err) => setTasksError(err instanceof Error ? err.message : "Failed to load tasks"))
        .finally(() => setTasksLoading(false));
    }
  }, [canAnalytics, canCrm]);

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

  const maxStageAmount = React.useMemo(() => {
    if (stageEntries.length === 0) return 1;
    return Math.max(1, ...stageEntries.map(([, v]) => v.amount_minor || v.count || 1));
  }, [stageEntries]);

  const leadColumns: DataTableColumn<Lead>[] = [
    {
      key: "name",
      header: "Lead",
      render: (r) => (
        <Link
          href={`/crm/records/lead/${r.id}`}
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
          <Button
            size="sm"
            variant="secondary"
            leftIcon={<RefreshCw className="h-3.5 w-3.5" />}
            onClick={() => void loadDashboard()}
          >
            Refresh
          </Button>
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
          label="Calls Recorded"
          value={summary ? summary.calls_and_recordings.total_calls : null}
          unavailableLabel={canAnalytics ? "Unavailable" : "Restricted"}
          context={
            summary
              ? `${summary.calls_and_recordings.connected_calls} connected`
              : undefined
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

      {/* Main 2-Column Workspace Grid */}
      <div className="grid gap-3 lg:grid-cols-12">
        <div className="space-y-3 lg:col-span-8">
          {/* Pipeline Stage Distribution */}
          <Card>
            <CardHeader>
              <div>
                <CardTitle>Pipeline by Stage</CardTitle>
                <CardDescription>
                  Live stage breakdown across your authorized scope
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
              <div className="space-y-2.5">
                <Skeleton className="h-5 w-full" />
                <Skeleton className="h-5 w-5/6" />
                <Skeleton className="h-5 w-4/6" />
              </div>
            ) : stageEntries.length === 0 ? (
              <EmptyState
                title="No pipeline deals yet"
                description="Create an opportunity or convert a lead to see stage distribution."
              />
            ) : (
              <div className="space-y-2.5">
                {stageEntries.map(([stageName, stats]) => {
                  const metric = stats.amount_minor || stats.count;
                  const pct = Math.max(6, Math.round((metric / maxStageAmount) * 100));
                  return (
                    <div key={stageName} className="space-y-1">
                      <div className="flex items-center justify-between text-[12px]">
                        <span className="font-medium text-[var(--dn-color-text-strong)]">
                          {stageName}
                        </span>
                        <span className="dn-tabular text-[var(--dn-color-text-secondary)]">
                          {stats.count} deals · {formatInrMinor(stats.amount_minor)}
                        </span>
                      </div>
                      <div className="h-2 w-full overflow-hidden rounded-full bg-[var(--dn-palette-canvas)]">
                        <div
                          className="h-full rounded-full bg-[var(--dn-color-primary)]"
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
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
                View all leads
              </Link>
            </div>
            <DataTable
              columns={leadColumns}
              rows={leads}
              rowKey={(r) => r.id}
              loading={leadsLoading}
              error={leadsError}
              emptyTitle="No leads yet"
              emptyDescription="Add your first lead from the Leads workspace."
            />
          </div>
        </div>

        {/* Right Rail: Tasks */}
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
        </div>
      </div>
    </div>
  );
}
