"use client";

import * as React from "react";
import Link from "next/link";
import {
  Bot,
  Briefcase,
  CheckSquare,
  GitBranch,
  PhoneCall,
  Plus,
  RefreshCw,
  Target,
  Users,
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
import {
  DonutDistributionChart,
  KpiSparkCard,
  PolarBreakdownChart,
  SemiCircularGauge,
} from "@/components/data-display/DashboardCharts";
import { SvgPerformanceChart } from "@/components/data-display/SvgPerformanceChart";
import { StaggerGrid } from "@/components/motion/StaggerGrid";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState, ErrorPanel } from "@/components/feedback/StatePanels";
import { Skeleton } from "@/components/feedback/Skeleton";
import { cn } from "@/lib/cn";

type PeriodPreset = "7d" | "30d" | "all";

export default function DashboardPage() {
  const { activeOrganization, hasPermission } = useAuth();
  const canAnalytics = hasPermission("analytics:read");
  const canCrm = hasPermission("crm:read");

  const [period, setPeriod] = React.useState<PeriodPreset>("30d");
  const [summary, setSummary] = React.useState<AnalyticsSummary | null>(null);
  const [summaryError, setSummaryError] = React.useState<string | null>(null);
  const [summaryLoading, setSummaryLoading] = React.useState(canAnalytics);

  const [leads, setLeads] = React.useState<Lead[]>([]);
  const [leadsTotal, setLeadsTotal] = React.useState<number | null>(null);
  const [leadsLoading, setLeadsLoading] = React.useState(canCrm);

  const [deals, setDeals] = React.useState<Opportunity[]>([]);
  const [dealsLoading, setDealsLoading] = React.useState(canCrm);

  const [tasks, setTasks] = React.useState<Task[]>([]);
  const [tasksLoading, setTasksLoading] = React.useState(canCrm);

  const loadDashboard = React.useCallback(async () => {
    if (canAnalytics) {
      setSummaryLoading(true);
      setSummaryError(null);
      const params = new URLSearchParams();
      if (period !== "all") {
        const days = period === "7d" ? 7 : 30;
        params.set("from_dt", new Date(Date.now() - days * 86_400_000).toISOString());
      }
      const qs = params.toString();
      apiFetch<AnalyticsSummary>(`/api/v1/analytics/summary${qs ? `?${qs}` : ""}`)
        .then(setSummary)
        .catch((err) => setSummaryError(err instanceof Error ? err.message : "Analytics unavailable"))
        .finally(() => setSummaryLoading(false));
    }

    if (canCrm) {
      setLeadsLoading(true);
      apiFetch<PaginatedResponse<Lead>>("/api/v1/crm/leads?limit=4&offset=0")
        .then((res) => {
          setLeads(res.items);
          setLeadsTotal(res.total);
        })
        .catch(() => setLeads([]))
        .finally(() => setLeadsLoading(false));

      setDealsLoading(true);
      apiFetch<PaginatedResponse<Opportunity>>("/api/v1/crm/opportunities?limit=5&offset=0")
        .then((res) => setDeals(res.items))
        .catch(() => setDeals([]))
        .finally(() => setDealsLoading(false));

      setTasksLoading(true);
      apiFetch<PaginatedResponse<Task>>("/api/v1/crm/tasks?limit=5&offset=0")
        .then((res) => setTasks(res.items))
        .catch(() => setTasks([]))
        .finally(() => setTasksLoading(false));
    }
  }, [canAnalytics, canCrm, period]);

  React.useEffect(() => {
    void loadDashboard();
  }, [loadDashboard, activeOrganization?.id]);

  const totalPipelineMinor = React.useMemo(() => {
    if (!summary) return 0;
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

  const donutSlices = React.useMemo(
    () => stageEntries.map(([name, bucket]) => ({ label: name, value: bucket.count })),
    [stageEntries],
  );

  const polarItems = React.useMemo(() => {
    if (!summary) return [];
    return [
      { label: "Connected", value: summary.calls_and_recordings.connected_calls },
      { label: "Recorded", value: summary.calls_and_recordings.recordings_total },
      { label: "AI Done", value: summary.calls_and_recordings.recordings_completed },
      { label: "Unrecorded", value: summary.calls_and_recordings.calls_without_recording },
    ];
  }, [summary]);

  return (
    <div className="space-y-3.5">
      <PageHeader
        title="CRM Dashboard"
        breadcrumb={`Home  >  Dashboards  >  ${activeOrganization?.name ?? "Overview"}`}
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

      {/* TOP SECTION: 8 cols (2x2 KPI Spark Cards) + 4 cols (Sales Report Gauge) */}
      <div className="grid gap-3 lg:grid-cols-12">
        <StaggerGrid className="grid gap-3 sm:grid-cols-2 lg:col-span-8">
          <KpiSparkCard
            label="Total Leads"
            value={leadsTotal !== null ? leadsTotal.toLocaleString("en-IN") : "—"}
            subtext={activeOrganization ? activeOrganization.name : "Active workspace"}
            statusText="Pipeline intake"
            progressPct={leadsTotal && leadsTotal > 0 ? 74 : 18}
            icon={<Users className="h-4 w-4" />}
            loading={leadsLoading}
            tone="teal"
          />
          <KpiSparkCard
            label="Active Deals"
            value={summary ? summary.pipeline.total_deals.toLocaleString("en-IN") : "—"}
            subtext={formatInrMinor(totalPipelineMinor)}
            statusText="Healthy pipeline"
            progressPct={summary && summary.pipeline.total_deals > 0 ? 78 : 15}
            icon={<Briefcase className="h-4 w-4" />}
            loading={summaryLoading}
            tone="primary"
          />
          <KpiSparkCard
            label="Total Calls"
            value={summary ? summary.calls_and_recordings.total_calls.toLocaleString("en-IN") : "—"}
            subtext={
              summary
                ? summary.calls_and_recordings.talk_time_status === "measured"
                  ? `Talk: ${formatDurationSeconds(summary.calls_and_recordings.total_talk_seconds)}`
                  : "Talk time unavailable"
                : undefined
            }
            statusText={
              summary ? `${summary.calls_and_recordings.connected_calls} connected` : "Call logs"
            }
            progressPct={summary && summary.calls_and_recordings.total_calls > 0 ? 68 : 12}
            icon={<PhoneCall className="h-4 w-4" />}
            loading={summaryLoading}
            tone="teal"
          />
          <KpiSparkCard
            label="AI Recordings"
            value={
              summary
                ? `${summary.calls_and_recordings.recordings_completed}/${summary.calls_and_recordings.recordings_total}`
                : "—"
            }
            subtext={
              summary && summary.calls_and_recordings.recordings_failed > 0
                ? `${summary.calls_and_recordings.recordings_failed} failed`
                : "Evidence-linked"
            }
            statusText="Completed / Total"
            progressPct={
              summary && summary.calls_and_recordings.recordings_total > 0
                ? Math.round(
                    (summary.calls_and_recordings.recordings_completed /
                      summary.calls_and_recordings.recordings_total) *
                      100,
                  )
                : 10
            }
            icon={<Bot className="h-4 w-4" />}
            loading={summaryLoading}
            tone={
              summary && summary.calls_and_recordings.recordings_failed > 0 ? "copper" : "success"
            }
          />
        </StaggerGrid>

        {/* Right 4 cols: Sales Report Semi-Circular Gauge */}
        <Card className="flex flex-col justify-between lg:col-span-4">
          <CardHeader className="pb-1">
            <div>
              <CardTitle>Sales Report</CardTitle>
              <CardDescription>Pipeline &amp; Follow-up Summary</CardDescription>
            </div>
            <Badge tone="info">{summary?.scope ?? "scoped"}</Badge>
          </CardHeader>

          {summaryLoading ? (
            <Skeleton className="my-4 h-28 w-full" />
          ) : (
            <SemiCircularGauge
              valueText={formatInrMinor(totalPipelineMinor)}
              caption="Open Pipeline"
              percent={summary && summary.pipeline.total_deals > 0 ? 72 : 12}
            />
          )}

          <div className="grid grid-cols-2 gap-2 border-t border-[var(--dn-color-divider)] pt-3">
            <div>
              <p className="text-[11px] text-[var(--dn-color-text-secondary)]">Active Deals</p>
              <p className="dn-tabular text-[15px] font-bold text-[var(--dn-color-text-strong)]">
                {summary ? summary.pipeline.total_deals : "—"}
              </p>
            </div>
            <div className="text-right">
              <p className="text-[11px] text-[var(--dn-color-text-secondary)]">Overdue Tasks</p>
              <p className="dn-tabular text-[15px] font-bold text-[var(--dn-color-text-strong)]">
                {summary ? summary.tasks.overdue_tasks : "—"}
              </p>
            </div>
          </div>
        </Card>
      </div>

      {/* MIDDLE SECTION: 8 cols (Deal Pipeline Analytics) + 4 cols (Recent Leads) */}
      <div className="grid gap-3 lg:grid-cols-12">
        <Card className="lg:col-span-8">
          <CardHeader>
            <div>
              <CardTitle>Deal Pipeline Analytics</CardTitle>
              <CardDescription>
                {summary ? `Updated ${formatDateTime(summary.freshness_utc)}` : "Live trend"}
              </CardDescription>
            </div>
            <div className="inline-flex rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-0.5 text-[11px] font-medium">
              {(
                [
                  { id: "7d", label: "7 Days" },
                  { id: "30d", label: "30 Days" },
                  { id: "all", label: "All Time" },
                ] as const
              ).map((opt) => (
                <button
                  key={opt.id}
                  type="button"
                  onClick={() => setPeriod(opt.id)}
                  className={cn(
                    "rounded-[5px] px-2.5 py-1 transition-colors",
                    period === opt.id
                      ? "bg-[var(--dn-palette-deep-navy)] text-white"
                      : "text-[var(--dn-color-text-secondary)] hover:text-[var(--dn-color-text-strong)]",
                  )}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </CardHeader>

          {summaryLoading ? (
            <Skeleton className="h-[180px] w-full" />
          ) : (
            <SvgPerformanceChart
              points={chartPoints}
              primaryLabel={stageEntries.length > 0 ? "Stage Value (INR)" : "Call Volume"}
              secondaryLabel={stageEntries.length > 0 ? "Deal Count" : undefined}
            />
          )}
        </Card>

        {/* Right 4 cols: Recent Leads Directory */}
        <Card className="flex flex-col justify-between lg:col-span-4">
          <div>
            <CardHeader>
              <div>
                <CardTitle>Recent Leads</CardTitle>
                <CardDescription>Latest CRM prospects</CardDescription>
              </div>
              <Target className="h-4 w-4 text-[var(--dn-color-sidebar)]" />
            </CardHeader>

            {leadsLoading ? (
              <div className="space-y-2">
                <Skeleton className="h-10 w-full" />
                <Skeleton className="h-10 w-full" />
              </div>
            ) : leads.length === 0 ? (
              <EmptyState title="No leads yet" description="Create a lead to get started." />
            ) : (
              <ul className="divide-y divide-[var(--dn-color-divider)]">
                {leads.map((lead) => (
                  <li key={lead.id} className="flex items-center justify-between gap-2.5 py-2.5 first:pt-0">
                    <div className="flex min-w-0 items-center gap-2.5">
                      <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[var(--dn-palette-canvas)] text-[11px] font-semibold text-[var(--dn-color-text-strong)]">
                        {lead.full_name.slice(0, 2).toUpperCase()}
                      </span>
                      <div className="min-w-0">
                        <Link
                          href={`/crm/leads/${lead.id}`}
                          className="block truncate text-[12.5px] font-semibold text-[var(--dn-color-text-strong)] hover:text-[var(--dn-color-primary)]"
                        >
                          {lead.full_name}
                        </Link>
                        <p className="dn-tabular truncate text-[11px] text-[var(--dn-color-text-secondary)]">
                          {lead.normalized_phone || lead.phone || "No phone"}
                        </p>
                      </div>
                    </div>
                    <Badge tone="neutral">{lead.disposition || "New"}</Badge>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <Link
            href="/crm/leads"
            className="mt-3 inline-flex h-8 w-full items-center justify-center rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] text-[12px] font-medium text-[var(--dn-color-text-strong)] hover:bg-[var(--dn-palette-canvas)]"
          >
            Show More →
          </Link>
        </Card>
      </div>

      {/* BOTTOM SECTION: 8 cols (Recent Deals + Activities + Donut) + 4 cols (Polar + Quick Actions) */}
      <div className="grid gap-3 lg:grid-cols-12">
        <div className="space-y-3 lg:col-span-8">
          {/* Recent Deals Table */}
          <Card padding="none" className="overflow-hidden">
            <div className="flex items-center justify-between border-b border-[var(--dn-color-divider)] px-4 py-3">
              <div>
                <h2 className="text-[14.5px] font-semibold text-[var(--dn-color-text-strong)]">
                  Recent Deals
                </h2>
                <p className="text-[11.5px] text-[var(--dn-color-text-secondary)]">
                  Active Deals Pipeline Overview
                </p>
              </div>
              <Link
                href="/crm/deals"
                className="rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] px-2.5 py-1 text-[11.5px] font-medium text-[var(--dn-color-text-strong)] hover:bg-[var(--dn-palette-canvas)]"
              >
                Open Board
              </Link>
            </div>

            {dealsLoading ? (
              <div className="p-4">
                <Skeleton className="h-20 w-full" />
              </div>
            ) : deals.length === 0 ? (
              <EmptyState title="No deals yet" description="Convert a lead or create a deal." />
            ) : (
              <div className="dn-native-scroll overflow-x-auto">
                <table className="w-full border-collapse text-left text-[12.5px]">
                  <thead>
                    <tr className="border-b border-[var(--dn-color-divider)] bg-[var(--dn-palette-canvas)]">
                      <th className="px-4 py-2 text-[11px] font-semibold text-[var(--dn-color-text-secondary)]">
                        Deal
                      </th>
                      <th className="px-4 py-2 text-[11px] font-semibold text-[var(--dn-color-text-secondary)]">
                        ID
                      </th>
                      <th className="px-4 py-2 text-right text-[11px] font-semibold text-[var(--dn-color-text-secondary)]">
                        Value
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--dn-color-divider)]">
                    {deals.map((d) => (
                      <tr key={d.id} className="hover:bg-[var(--dn-palette-canvas)]">
                        <td className="px-4 py-2.5 font-medium text-[var(--dn-color-text-strong)]">
                          <Link href={`/crm/records/opportunity/${d.id}`} className="hover:text-[var(--dn-color-primary)]">
                            {d.title}
                          </Link>
                        </td>
                        <td className="dn-tabular px-4 py-2.5 text-[var(--dn-color-text-secondary)]">
                          DEAL-{d.id.slice(0, 8).toUpperCase()}
                        </td>
                        <td className="dn-tabular px-4 py-2.5 text-right font-semibold text-[var(--dn-color-success)]">
                          {formatInrMinor(d.amount_minor, d.currency_code)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>

          {/* 2-col split: Follow-up Tasks + Deal Stage Distribution Donut */}
          <div className="grid gap-3 md:grid-cols-2">
            <Card>
              <CardHeader>
                <div>
                  <CardTitle>Follow-up Tasks</CardTitle>
                  <CardDescription>Assigned activities &amp; reminders</CardDescription>
                </div>
                <Link href="/tasks" className="text-[12px] font-medium text-[var(--dn-color-primary)] hover:underline">
                  All
                </Link>
              </CardHeader>
              {tasksLoading ? (
                <Skeleton className="h-24 w-full" />
              ) : tasks.length === 0 ? (
                <EmptyState title="No tasks scheduled" description="Create follow-ups in Tasks." />
              ) : (
                <ul className="divide-y divide-[var(--dn-color-divider)]">
                  {tasks.map((task) => (
                    <li key={task.id} className="flex items-start justify-between gap-2 py-2 first:pt-0 last:pb-0">
                      <div className="flex items-start gap-2.5">
                        <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-[var(--dn-color-primary-subtle)] text-[var(--dn-color-primary)]">
                          <CheckSquare className="h-3.5 w-3.5" />
                        </span>
                        <div>
                          <p className="text-[12.5px] font-medium text-[var(--dn-color-text-strong)]">
                            {task.title}
                          </p>
                          <p className="dn-tabular text-[11px] text-[var(--dn-color-text-secondary)]">
                            {formatDateTime(task.due_at)}
                          </p>
                        </div>
                      </div>
                      <Badge tone={task.status === "completed" ? "success" : "neutral"}>
                        {task.status}
                      </Badge>
                    </li>
                  ))}
                </ul>
              )}
            </Card>

            <Card>
              <CardHeader>
                <div>
                  <CardTitle>Deal Stage Distribution</CardTitle>
                  <CardDescription>Current pipeline breakdown</CardDescription>
                </div>
              </CardHeader>
              {donutSlices.length === 0 ? (
                <EmptyState title="No stage data" description="Pipeline stage counts appear here." />
              ) : (
                <DonutDistributionChart
                  slices={donutSlices}
                  centerLabel="Total Deals"
                  centerValue={summary?.pipeline.total_deals ?? 0}
                />
              )}
            </Card>
          </div>
        </div>

        {/* Right 4 cols: Call Mix Polar + Quick Actions 2x2 */}
        <div className="space-y-3 lg:col-span-4">
          <Card>
            <CardHeader>
              <div>
                <CardTitle>Call &amp; Recording Mix</CardTitle>
                <CardDescription>Coverage across your scope</CardDescription>
              </div>
            </CardHeader>
            {polarItems.length === 0 ? (
              <EmptyState title="No call metrics" description="Log calls or upload audio." />
            ) : (
              <PolarBreakdownChart items={polarItems} />
            )}
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle>Quick Actions</CardTitle>
            </CardHeader>
            <div className="grid grid-cols-2 gap-2">
              <Link
                href="/crm/leads"
                className="flex flex-col items-center justify-center gap-1.5 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-3 text-[12px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)]"
              >
                <Plus className="h-4 w-4 text-[var(--dn-color-primary)]" />
                Add Lead
              </Link>
              <Link
                href="/calls"
                className="flex flex-col items-center justify-center gap-1.5 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-3 text-[12px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)]"
              >
                <PhoneCall className="h-4 w-4 text-[var(--dn-color-chart-teal)]" />
                Call Logs
              </Link>
              <Link
                href="/crm/deals"
                className="flex flex-col items-center justify-center gap-1.5 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-3 text-[12px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)]"
              >
                <GitBranch className="h-4 w-4 text-[var(--dn-color-accent-warm)]" />
                Pipeline
              </Link>
              <Link
                href="/tasks"
                className="flex flex-col items-center justify-center gap-1.5 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-3 text-[12px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)]"
              >
                <CheckSquare className="h-4 w-4 text-[var(--dn-color-success)]" />
                Tasks
              </Link>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
