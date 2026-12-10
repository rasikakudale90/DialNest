"use client";

import * as React from "react";
import Link from "next/link";
import { Plus } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { Opportunity, Pipeline } from "@/lib/api/crm-types";
import { PaginatedResponse } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { formatDateTime, formatInrMinor } from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Tabs } from "@/components/ui/Tabs";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { Dialog } from "@/components/ui/Dialog";
import { Input, Select } from "@/components/ui/Input";
import { EmptyState, ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

export default function DealsPipelinePage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canRead = hasPermission("crm:read");
  const canWrite = hasPermission("crm:write");

  const [viewMode, setViewMode] = React.useState<"board" | "table">("board");
  const [pipelines, setPipelines] = React.useState<Pipeline[]>([]);
  const [selectedPipelineId, setSelectedPipelineId] = React.useState<string>("");
  const [deals, setDeals] = React.useState<Opportunity[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [createOpen, setCreateOpen] = React.useState(false);
  const [dealTitle, setDealTitle] = React.useState("");
  const [amountInr, setAmountInr] = React.useState("");
  const [stageId, setStageId] = React.useState("");
  const [submitting, setSubmitting] = React.useState(false);

  const load = React.useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    setError(null);
    try {
      const [pipeRes, dealsRes] = await Promise.all([
        apiFetch<Pipeline[]>("/api/v1/crm/pipelines"),
        apiFetch<PaginatedResponse<Opportunity>>("/api/v1/crm/opportunities?limit=50&offset=0"),
      ]);
      setPipelines(pipeRes);
      if (pipeRes.length > 0 && !selectedPipelineId) {
        const def = pipeRes.find((p) => p.is_default) ?? pipeRes[0];
        if (def) {
          setSelectedPipelineId(def.id);
          if (def.stages[0]) setStageId(def.stages[0].id);
        }
      }
      setDeals(dealsRes.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load pipeline.");
    } finally {
      setLoading(false);
    }
  }, [canRead, selectedPipelineId]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const activePipeline = React.useMemo(
    () => pipelines.find((p) => p.id === selectedPipelineId) ?? pipelines[0] ?? null,
    [pipelines, selectedPipelineId],
  );

  const stages = React.useMemo(
    () => [...(activePipeline?.stages ?? [])].sort((a, b) => a.position - b.position),
    [activePipeline],
  );

  const stageMap = React.useMemo(
    () => new Map(stages.map((s) => [s.id, s])),
    [stages],
  );

  const handleTransitionStage = async (deal: Opportunity, nextStageId: string) => {
    if (deal.stage_id === nextStageId) return;
    try {
      await apiFetch(`/api/v1/crm/opportunities/${deal.id}/stage`, {
        method: "POST",
        body: { to_stage_id: nextStageId, version: deal.version },
      });
      pushToast({ tone: "success", title: "Stage updated" });
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Stage transition failed",
        description: err instanceof Error ? err.message : "Concurrent edit or invalid transition.",
      });
    }
  };

  const handleCreateDeal = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activePipeline) return;
    setSubmitting(true);
    try {
      const amountNum = Number(amountInr);
      await apiFetch("/api/v1/crm/opportunities", {
        method: "POST",
        body: {
          title: dealTitle.trim(),
          pipeline_id: activePipeline.id,
          stage_id: stageId || stages[0]?.id,
          amount_minor: Number.isFinite(amountNum) && amountNum > 0 ? Math.round(amountNum * 100) : 0,
          currency_code: "INR",
        },
      });
      pushToast({ tone: "success", title: "Deal created" });
      setCreateOpen(false);
      setDealTitle("");
      setAmountInr("");
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Could not create deal",
        description: err instanceof Error ? err.message : "Validation error.",
      });
    } finally {
      setSubmitting(false);
    }
  };

  if (!canRead) return <PermissionDenied />;

  const tableColumns: DataTableColumn<Opportunity>[] = [
    {
      key: "title",
      header: "Opportunity",
      render: (r) => (
        <Link
          href={`/crm/records/opportunity/${r.id}`}
          className="font-medium text-[var(--dn-color-text-strong)] hover:text-[var(--dn-color-primary)]"
        >
          {r.title}
        </Link>
      ),
    },
    {
      key: "stage",
      header: "Stage",
      render: (r) => {
        const st = stageMap.get(r.stage_id);
        return (
          <Badge tone={st?.is_closed_won ? "success" : st?.is_closed_lost ? "danger" : "info"}>
            {st?.name ?? "Stage"}
          </Badge>
        );
      },
    },
    {
      key: "amount",
      header: "Value",
      align: "right",
      render: (r) => formatInrMinor(r.amount_minor, r.currency_code),
    },
    {
      key: "close",
      header: "Expected Close",
      render: (r) => formatDateTime(r.expected_close_date),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Sales Pipeline"
        description="Stage-based opportunity tracking with optimistic concurrency protection."
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <Tabs
              activeId={viewMode}
              onChange={(id) => setViewMode(id as "board" | "table")}
              items={[
                { id: "board", label: "Board" },
                { id: "table", label: "Table", count: deals.length },
              ]}
            />
            {canWrite && activePipeline && (
              <Button
                size="sm"
                leftIcon={<Plus className="h-3.5 w-3.5" />}
                onClick={() => setCreateOpen(true)}
              >
                New deal
              </Button>
            )}
          </div>
        }
      />

      {error && <ErrorPanel message={error} onRetry={() => void load()} />}

      {viewMode === "table" ? (
        <DataTable
          columns={tableColumns}
          rows={deals}
          rowKey={(r) => r.id}
          loading={loading}
          emptyTitle="No deals in pipeline"
          emptyDescription="Create an opportunity or convert a qualified lead."
        />
      ) : stages.length === 0 && !loading ? (
        <Card>
          <EmptyState
            title="No pipeline stages configured"
            description="Create a default pipeline in organization settings to track deals."
          />
        </Card>
      ) : (
        <div className="dn-native-scroll flex gap-3 overflow-x-auto pb-2">
          {stages.map((stage) => {
            const stageDeals = deals.filter((d) => d.stage_id === stage.id);
            const totalMinor = stageDeals.reduce((sum, d) => sum + (d.amount_minor ?? 0), 0);
            return (
              <div
                key={stage.id}
                className="flex w-[280px] shrink-0 flex-col rounded-[var(--dn-radius-card)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-2.5"
              >
                <div className="mb-2.5 flex items-center justify-between px-1">
                  <div>
                    <h2 className="text-[12.5px] font-semibold text-[var(--dn-color-text-strong)]">
                      {stage.name}
                    </h2>
                    <p className="dn-tabular text-[11px] text-[var(--dn-color-text-secondary)]">
                      {stageDeals.length} deals · {formatInrMinor(totalMinor)}
                    </p>
                  </div>
                </div>

                <div className="space-y-2">
                  {stageDeals.map((deal) => (
                    <Card key={deal.id} padding="sm" className="space-y-2">
                      <Link
                        href={`/crm/records/opportunity/${deal.id}`}
                        className="block text-[13px] font-semibold text-[var(--dn-color-text-strong)] hover:text-[var(--dn-color-primary)]"
                      >
                        {deal.title}
                      </Link>
                      <p className="dn-tabular text-[13px] font-bold text-[var(--dn-color-primary)]">
                        {formatInrMinor(deal.amount_minor, deal.currency_code)}
                      </p>
                      {canWrite && (
                        <select
                          aria-label={`Move ${deal.title} stage`}
                          value={deal.stage_id}
                          onChange={(e) => void handleTransitionStage(deal, e.target.value)}
                          className="h-7 w-full rounded-[5px] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] px-2 text-[11.5px] text-[var(--dn-color-text-primary)]"
                        >
                          {stages.map((s) => (
                            <option key={s.id} value={s.id}>
                              {s.name}
                            </option>
                          ))}
                        </select>
                      )}
                    </Card>
                  ))}
                  {stageDeals.length === 0 && (
                    <p className="py-4 text-center text-[11.5px] text-[var(--dn-color-text-secondary)]">
                      No deals
                    </p>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      <Dialog open={createOpen} onClose={() => setCreateOpen(false)} title="Create opportunity">
        <form onSubmit={handleCreateDeal} className="space-y-3">
          <Input
            label="Deal title"
            required
            value={dealTitle}
            onChange={(e) => setDealTitle(e.target.value)}
            placeholder="Annual Fleet Plan"
          />
          <Input
            label="Amount (INR)"
            type="number"
            min="0"
            value={amountInr}
            onChange={(e) => setAmountInr(e.target.value)}
            placeholder="120000"
          />
          <Select
            label="Initial stage"
            value={stageId || stages[0]?.id || ""}
            onChange={(e) => setStageId(e.target.value)}
          >
            {stages.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </Select>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setCreateOpen(false)}>Cancel</Button>
            <Button type="submit" loading={submitting}>Create deal</Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
