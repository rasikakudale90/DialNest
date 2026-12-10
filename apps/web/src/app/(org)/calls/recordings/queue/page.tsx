"use client";

import * as React from "react";
import Link from "next/link";
import { RefreshCw } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { RecordingItem } from "@/lib/api/calls-types";
import { PaginatedResponse } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card } from "@/components/ui/Card";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { Badge, BadgeTone } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Tabs } from "@/components/ui/Tabs";
import { Dialog } from "@/components/ui/Dialog";
import { Input } from "@/components/ui/Input";
import { PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

function stateTone(state: string): BadgeTone {
  if (state === "completed") return "success";
  if (state.startsWith("failed")) return "danger";
  if (state === "processing" || state === "queued") return "info";
  return "warning";
}

export default function RecordingsQueuePage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canRead = hasPermission("recording:read");
  const canUpload = hasPermission("recording:upload");

  const [filter, setFilter] = React.useState<"all" | "pending" | "completed" | "failed">("all");
  const [items, setItems] = React.useState<RecordingItem[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [matchRecId, setMatchRecId] = React.useState<string | null>(null);
  const [matchCallId, setMatchCallId] = React.useState("");
  const [matching, setMatching] = React.useState(false);

  const load = React.useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<PaginatedResponse<RecordingItem> | RecordingItem[]>(
        "/api/v1/recordings?limit=50&offset=0",
      );
      setItems(Array.isArray(res) ? res : res.items ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load recordings queue.");
    } finally {
      setLoading(false);
    }
  }, [canRead]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const filtered = React.useMemo(() => {
    if (filter === "completed") return items.filter((r) => r.processing_state === "completed");
    if (filter === "failed") return items.filter((r) => r.processing_state.startsWith("failed"));
    if (filter === "pending") {
      return items.filter(
        (r) => r.processing_state !== "completed" && !r.processing_state.startsWith("failed"),
      );
    }
    return items;
  }, [items, filter]);

  const handleRetry = async (recordingId: string) => {
    try {
      await apiFetch(`/api/v1/recordings/${recordingId}/retry`, { method: "POST" });
      pushToast({ tone: "success", title: "Retry queued" });
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Retry failed",
        description: err instanceof Error ? err.message : "Unable to retry recording.",
      });
    }
  };

  const handleResolveMatch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!matchRecId || !matchCallId.trim()) return;
    setMatching(true);
    try {
      await apiFetch(`/api/v1/recordings/${matchRecId}/match`, {
        method: "POST",
        body: { call_id: matchCallId.trim() },
      });
      pushToast({ tone: "success", title: "Recording matched to call" });
      setMatchRecId(null);
      setMatchCallId("");
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Match failed",
        description: err instanceof Error ? err.message : "Could not match call ID.",
      });
    } finally {
      setMatching(false);
    }
  };

  if (!canRead) return <PermissionDenied />;

  const columns: DataTableColumn<RecordingItem>[] = [
    {
      key: "id",
      header: "Recording",
      render: (r) => (
        <span className="dn-tabular font-medium text-[var(--dn-color-text-strong)]">
          {r.id.slice(0, 8)}…
        </span>
      ),
    },
    { key: "source", header: "Source", render: (r) => r.source },
    {
      key: "state",
      header: "Processing State",
      render: (r) => <Badge tone={stateTone(r.processing_state)}>{r.processing_state}</Badge>,
    },
    {
      key: "match",
      header: "Call Match",
      render: (r) => (
        <div className="flex items-center gap-2">
          <Badge tone={r.match_status === "matched" ? "success" : "warning"}>
            {r.match_status}
          </Badge>
          {r.match_status !== "matched" && canUpload && (
            <button
              type="button"
              onClick={() => setMatchRecId(r.id)}
              className="text-[11px] font-medium text-[var(--dn-color-primary)] hover:underline"
            >
              Match
            </button>
          )}
        </div>
      ),
    },
    {
      key: "actions",
      header: "Actions",
      align: "right",
      render: (r) => (
        <div className="flex justify-end gap-2">
          {r.processing_state.startsWith("failed") && canUpload && (
            <Button
              size="sm"
              variant="secondary"
              leftIcon={<RefreshCw className="h-3 w-3" />}
              onClick={() => void handleRetry(r.id)}
            >
              Retry
            </Button>
          )}
          {r.call_id && (
            <Link
              href={`/calls/${r.call_id}/intelligence`}
              className="inline-flex items-center text-[12px] font-medium text-[var(--dn-color-primary)] hover:underline"
            >
              AI Report →
            </Link>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Transcribe & Recording Queue"
        description="Monitor recording ingestion, uncertain call matching, and AI transcription retries."
        actions={
          <Button
            size="sm"
            variant="secondary"
            leftIcon={<RefreshCw className="h-3.5 w-3.5" />}
            onClick={() => void load()}
          >
            Refresh
          </Button>
        }
      />

      {/* CallOS-inspired 3-step guide banner */}
      <Card className="bg-[var(--dn-palette-canvas)]">
        <div className="grid gap-2 text-[12px] text-[var(--dn-color-text-secondary)] sm:grid-cols-3">
          <div>
            <strong className="text-[var(--dn-color-text-strong)]">1. Locate Recording:</strong>{" "}
            Check status (Queued, Processing, Failed, or Unmatched).
          </div>
          <div>
            <strong className="text-[var(--dn-color-text-strong)]">2. Retry or Match:</strong>{" "}
            Re-queue failed jobs or link unmatched audio to a call.
          </div>
          <div>
            <strong className="text-[var(--dn-color-text-strong)]">3. Inspect AI Report:</strong>{" "}
            Open the speaker transcript &amp; evidence-linked insights once Completed.
          </div>
        </div>
      </Card>

      <Tabs
        activeId={filter}
        onChange={(id) => setFilter(id as typeof filter)}
        items={[
          { id: "all", label: "All", count: items.length },
          { id: "pending", label: "Pending / Processing" },
          { id: "completed", label: "Completed" },
          { id: "failed", label: "Failed" },
        ]}
      />

      <DataTable
        columns={columns}
        rows={filtered}
        rowKey={(r) => r.id}
        loading={loading}
        error={error}
        onRetry={() => void load()}
        emptyTitle="No recordings match this filter"
        emptyDescription="Upload authorized call audio from the Calls screen."
      />

      <Dialog
        open={Boolean(matchRecId)}
        onClose={() => setMatchRecId(null)}
        title="Resolve call-to-recording match"
      >
        <form onSubmit={handleResolveMatch} className="space-y-3">
          <Input
            label="Target Call UUID"
            required
            value={matchCallId}
            onChange={(e) => setMatchCallId(e.target.value)}
            placeholder="Enter the Call ID to associate"
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setMatchRecId(null)}>Cancel</Button>
            <Button type="submit" loading={matching}>Save match</Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
