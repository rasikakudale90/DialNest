"use client";

import * as React from "react";
import Link from "next/link";
import { History, PhoneCall, Plus, RefreshCw, Upload } from "lucide-react";
import { API_BASE_URL, apiFetch } from "@/lib/api/client";
import { CallRecord, RecordingItem } from "@/lib/api/calls-types";
import { PaginatedResponse } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { getAccessToken, getActiveOrganizationId } from "@/lib/auth/session-store";
import { formatDateTime, formatDurationSeconds } from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { Pagination } from "@/components/ui/Pagination";
import { Tabs } from "@/components/ui/Tabs";
import { Button } from "@/components/ui/Button";
import { Badge, BadgeTone } from "@/components/ui/Badge";
import { Dialog } from "@/components/ui/Dialog";
import { Input, Select } from "@/components/ui/Input";
import { ContactTimelineDrawer } from "@/components/calls/ContactTimelineDrawer";
import { PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

const PAGE_SIZE = 20;

function recordingStateTone(state: string | null): BadgeTone {
  if (!state) return "neutral";
  if (state === "completed") return "success";
  if (state.startsWith("failed")) return "danger";
  if (state === "processing" || state === "queued") return "info";
  return "warning";
}

export default function CallsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canCrmRead = hasPermission("crm:read");
  const canCrmWrite = hasPermission("crm:write");
  const canRecRead = hasPermission("recording:read");
  const canRecUpload = hasPermission("recording:upload");

  const [activeTab, setActiveTab] = React.useState<"calls" | "recordings">("calls");
  const [direction, setDirection] = React.useState("");
  const [calls, setCalls] = React.useState<CallRecord[]>([]);
  const [callsTotal, setCallsTotal] = React.useState(0);
  const [page, setPage] = React.useState(1);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [drawerCall, setDrawerCall] = React.useState<CallRecord | null>(null);

  const [recordings, setRecordings] = React.useState<RecordingItem[]>([]);
  const [recLoading, setRecLoading] = React.useState(false);
  const [recError, setRecError] = React.useState<string | null>(null);

  const [logCallOpen, setLogCallOpen] = React.useState(false);
  const [callPhone, setCallPhone] = React.useState("");
  const [callDirection, setCallDirection] = React.useState<"outgoing" | "incoming" | "missed">("outgoing");
  const [callDuration, setCallDuration] = React.useState("");
  const [savingCall, setSavingCall] = React.useState(false);

  const [uploadOpen, setUploadOpen] = React.useState(false);
  const [uploadCallId, setUploadCallId] = React.useState("");
  const [selectedFile, setSelectedFile] = React.useState<File | null>(null);
  const [uploading, setUploading] = React.useState(false);

  const loadCalls = React.useCallback(async () => {
    if (!canCrmRead) return;
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({
        limit: String(PAGE_SIZE),
        offset: String((page - 1) * PAGE_SIZE),
      });
      if (direction) params.set("direction", direction);
      const res = await apiFetch<PaginatedResponse<CallRecord>>(`/api/v1/calls?${params.toString()}`);
      setCalls(res.items);
      setCallsTotal(res.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load calls.");
    } finally {
      setLoading(false);
    }
  }, [canCrmRead, page, direction]);

  const loadRecordings = React.useCallback(async () => {
    if (!canRecRead) return;
    setRecLoading(true);
    setRecError(null);
    try {
      const res = await apiFetch<PaginatedResponse<RecordingItem> | RecordingItem[]>(
        "/api/v1/recordings?limit=50&offset=0",
      );
      setRecordings(Array.isArray(res) ? res : res.items ?? []);
    } catch (err) {
      setRecError(err instanceof Error ? err.message : "Failed to load recordings.");
    } finally {
      setRecLoading(false);
    }
  }, [canRecRead]);

  React.useEffect(() => {
    void loadCalls();
  }, [loadCalls]);

  React.useEffect(() => {
    if (activeTab === "recordings") {
      void loadRecordings();
    }
  }, [activeTab, loadRecordings]);

  const handleLogCall = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingCall(true);
    try {
      const dur = callDuration.trim() ? Number(callDuration) : undefined;
      await apiFetch("/api/v1/calls", {
        method: "POST",
        body: {
          direction: callDirection,
          phone_number: callPhone.trim(),
          duration_seconds: dur,
          source: "manual",
        },
      });
      pushToast({ tone: "success", title: "Call logged" });
      setLogCallOpen(false);
      setCallPhone("");
      setCallDuration("");
      void loadCalls();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Failed to log call",
        description: err instanceof Error ? err.message : "Validation error.",
      });
    } finally {
      setSavingCall(false);
    }
  };

  const handleUploadRecording = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;
    setUploading(true);
    try {
      const normalizedMime =
        selectedFile.type === "video/mp4"
          ? "audio/mp4"
          : selectedFile.type ||
            (selectedFile.name.toLowerCase().endsWith(".mp4") ||
            selectedFile.name.toLowerCase().endsWith(".m4a")
              ? "audio/mp4"
              : "audio/wav");

      const init = await apiFetch<{ recording_id: string; upload_url: string }>(
        "/api/v1/recordings/upload-sessions",
        {
          method: "POST",
          idempotencyKey: `web-${Date.now()}-${selectedFile.name}`,
          body: {
            filename: selectedFile.name,
            mime_type: normalizedMime,
            declared_bytes: selectedFile.size,
            source: "manual_import",
            call_id: uploadCallId.trim() || undefined,
          },
        },
      );

      const uploadTarget = init.upload_url.startsWith("http")
        ? init.upload_url
        : `${API_BASE_URL}${init.upload_url}`;
      const uploadHeaders = new Headers({
        "Content-Type": selectedFile.type || "audio/wav",
      });
      const token = getAccessToken();
      const orgId = getActiveOrganizationId();
      if (token && !init.upload_url.startsWith("http")) {
        uploadHeaders.set("Authorization", `Bearer ${token}`);
      }
      if (orgId && !init.upload_url.startsWith("http")) {
        uploadHeaders.set("X-Organization-Id", orgId);
      }

      const putRes = await fetch(uploadTarget, {
        method: "PUT",
        headers: uploadHeaders,
        body: selectedFile,
      });
      if (!putRes.ok) {
        throw new Error(`Audio upload failed with status ${putRes.status}`);
      }

      await apiFetch(`/api/v1/recordings/${init.recording_id}/finalize`, {
        method: "POST",
        body: {},
      });

      pushToast({
        tone: "success",
        title: "Recording uploaded",
        description: "Queued for asynchronous transcription & AI analysis.",
      });
      setUploadOpen(false);
      setSelectedFile(null);
      setUploadCallId("");
      void loadCalls();
      if (activeTab === "recordings") void loadRecordings();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Upload failed",
        description: err instanceof Error ? err.message : "Could not upload recording.",
      });
    } finally {
      setUploading(false);
    }
  };

  const handleRetry = async (recordingId: string) => {
    try {
      await apiFetch(`/api/v1/recordings/${recordingId}/retry`, { method: "POST" });
      pushToast({ tone: "success", title: "Retry queued" });
      void loadRecordings();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Retry failed",
        description: err instanceof Error ? err.message : "Cannot retry recording.",
      });
    }
  };

  if (!canCrmRead && !canRecRead) return <PermissionDenied />;

  const callColumns: DataTableColumn<CallRecord>[] = [
    {
      key: "phone",
      header: "Number",
      render: (r) => (
        <Link
          href={`/calls/${r.id}/intelligence`}
          className="dn-tabular font-medium text-[var(--dn-color-text-strong)] hover:text-[var(--dn-color-primary)]"
        >
          {r.normalized_phone || r.phone_number}
        </Link>
      ),
    },
    {
      key: "direction",
      header: "Direction",
      render: (r) => <Badge tone="neutral">{r.direction}</Badge>,
    },
    {
      key: "duration",
      header: "Duration",
      align: "right",
      render: (r) => formatDurationSeconds(r.duration_seconds),
    },
    {
      key: "source",
      header: "Source",
      render: (r) => <span className="text-[12px] text-[var(--dn-color-text-secondary)]">{r.source}</span>,
    },
    {
      key: "recording",
      header: "Recording / AI",
      render: (r) =>
        r.recording_id ? (
          <Badge tone={recordingStateTone(r.recording_processing_state)}>
            {r.recording_processing_state ?? "uploaded"}
          </Badge>
        ) : (
          <span className="text-[11.5px] text-[var(--dn-color-text-secondary)]">
            No recording
          </span>
        ),
    },
    {
      key: "occurred",
      header: "Occurred At",
      render: (r) => <span className="dn-tabular">{formatDateTime(r.occurred_at)}</span>,
    },
    {
      key: "timeline",
      header: "Timeline",
      align: "right",
      render: (r) => (
        <Button
          size="sm"
          variant="secondary"
          leftIcon={<History className="h-3.5 w-3.5" />}
          onClick={(e) => {
            e.stopPropagation();
            setDrawerCall(r);
          }}
        >
          Timeline
        </Button>
      ),
    },
  ];

  const recColumns: DataTableColumn<RecordingItem>[] = [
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
      header: "Processing",
      render: (r) => (
        <Badge tone={recordingStateTone(r.processing_state)}>{r.processing_state}</Badge>
      ),
    },
    {
      key: "match",
      header: "Call Match",
      render: (r) => <Badge tone="neutral">{r.match_status}</Badge>,
    },
    {
      key: "actions",
      header: "Actions",
      align: "right",
      render: (r) =>
        r.processing_state.startsWith("failed") && canRecUpload ? (
          <Button
            size="sm"
            variant="secondary"
            leftIcon={<RefreshCw className="h-3 w-3" />}
            onClick={() => void handleRetry(r.id)}
          >
            Retry
          </Button>
        ) : r.call_id ? (
          <Link
            href={`/calls/${r.call_id}/intelligence`}
            className="text-[12px] font-medium text-[var(--dn-color-primary)] hover:underline"
          >
            Inspect AI
          </Link>
        ) : null,
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Calls & Recordings"
        description="Call logs with Contact Timeline drawer, authorized recording uploads, and AI status."
        actions={
          <div className="flex flex-wrap gap-2">
            {canRecUpload && (
              <Button
                size="sm"
                variant="secondary"
                leftIcon={<Upload className="h-3.5 w-3.5" />}
                onClick={() => setUploadOpen(true)}
              >
                Upload audio
              </Button>
            )}
            {canCrmWrite && (
              <Button
                size="sm"
                leftIcon={<Plus className="h-3.5 w-3.5" />}
                onClick={() => setLogCallOpen(true)}
              >
                Log call
              </Button>
            )}
          </div>
        }
      />

      <div className="flex flex-wrap items-center justify-between gap-2">
        <Tabs
          activeId={activeTab}
          onChange={(id) => setActiveTab(id as "calls" | "recordings")}
          items={[
            { id: "calls", label: "Call Logs", count: callsTotal },
            ...(canRecRead ? [{ id: "recordings", label: "Recordings Queue" }] : []),
          ]}
        />

        {activeTab === "calls" && (
          <select
            aria-label="Filter by direction"
            value={direction}
            onChange={(e) => {
              setDirection(e.target.value);
              setPage(1);
            }}
            className="h-9 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-3 text-[12.5px]"
          >
            <option value="">All directions</option>
            <option value="incoming">Incoming</option>
            <option value="outgoing">Outgoing</option>
            <option value="missed">Missed</option>
          </select>
        )}
      </div>

      {activeTab === "calls" ? (
        <DataTable
          columns={callColumns}
          rows={calls}
          rowKey={(r) => r.id}
          loading={loading}
          error={error}
          onRetry={() => void loadCalls()}
          emptyTitle="No calls logged yet"
          emptyDescription="Calls synced from authorized devices or logged manually appear here."
          footer={<Pagination page={page} pageSize={PAGE_SIZE} total={callsTotal} onPageChange={setPage} />}
        />
      ) : (
        <DataTable
          columns={recColumns}
          rows={recordings}
          rowKey={(r) => r.id}
          loading={recLoading}
          error={recError}
          onRetry={() => void loadRecordings()}
          emptyTitle="No recordings in queue"
          emptyDescription="Upload an authorized audio file to begin transcription and AI review."
        />
      )}

      <ContactTimelineDrawer
        open={Boolean(drawerCall)}
        onClose={() => setDrawerCall(null)}
        selectedCall={drawerCall}
        allCalls={calls}
        canPlayback={canRecRead}
      />

      <Dialog open={logCallOpen} onClose={() => setLogCallOpen(false)} title="Log call metadata">
        <form onSubmit={handleLogCall} className="space-y-3">
          <Input
            label="Phone number"
            required
            value={callPhone}
            onChange={(e) => setCallPhone(e.target.value)}
            placeholder="+91 98765 43210"
          />
          <Select
            label="Direction"
            value={callDirection}
            onChange={(e) => setCallDirection(e.target.value as "outgoing" | "incoming" | "missed")}
          >
            <option value="outgoing">Outgoing</option>
            <option value="incoming">Incoming</option>
            <option value="missed">Missed</option>
          </Select>
          <Input
            label="Duration (seconds, leave blank if unavailable)"
            type="number"
            min="0"
            value={callDuration}
            onChange={(e) => setCallDuration(e.target.value)}
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setLogCallOpen(false)}>Cancel</Button>
            <Button type="submit" loading={savingCall} leftIcon={<PhoneCall className="h-3.5 w-3.5" />}>
              Save call
            </Button>
          </div>
        </form>
      </Dialog>

      <Dialog
        open={uploadOpen}
        onClose={() => setUploadOpen(false)}
        title="Upload authorized call recording"
        description="Only upload audio recorded with lawful consent and organization authorization."
      >
        <form onSubmit={handleUploadRecording} className="space-y-3">
          <Input
            label="Linked Call ID (optional)"
            value={uploadCallId}
            onChange={(e) => setUploadCallId(e.target.value)}
            placeholder="UUID of an existing call"
          />
          <div className="rounded-[var(--dn-radius-control)] border border-dashed border-[var(--dn-color-outline)] bg-[var(--dn-palette-canvas)] p-4">
            <label
              htmlFor="audio-file-input"
              className="block text-[12px] font-medium text-[var(--dn-color-text-strong)]"
            >
              Audio file (.wav, .mp3, .m4a, .mp4, .ogg — max 50 MB)
            </label>
            <input
              id="audio-file-input"
              type="file"
              accept="audio/*,.mp4,.m4a,.wav,.mp3,.ogg,.webm,.amr"
              required
              onChange={(e) => setSelectedFile(e.target.files?.[0] ?? null)}
              className="mt-2 block w-full text-[12.5px] text-[var(--dn-color-text-primary)]"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setUploadOpen(false)}>Cancel</Button>
            <Button type="submit" loading={uploading} disabled={!selectedFile}>
              Upload &amp; queue
            </Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
