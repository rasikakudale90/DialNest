"use client";

import * as React from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  Bot,
  CheckCircle2,
  Copy,
  Edit3,
  RefreshCw,
  Search,
  Volume2,
} from "lucide-react";
import { API_BASE_URL, apiFetch } from "@/lib/api/client";
import { CallRecord, RecordingIntelligence } from "@/lib/api/calls-types";
import { useAuth } from "@/lib/auth/AuthContext";
import { formatDateTime, formatDurationSeconds } from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Dialog } from "@/components/ui/Dialog";
import { Input, Textarea } from "@/components/ui/Input";
import { EmptyState, ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";
import { Skeleton } from "@/components/feedback/Skeleton";
import { useToast } from "@/components/feedback/Toast";
import { cn } from "@/lib/cn";

function formatMs(ms: number | null): string {
  if (ms === null) return "—";
  const totalSec = Math.floor(ms / 1000);
  const mins = Math.floor(totalSec / 60);
  const secs = totalSec % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

export default function CallDetailPage() {
  const params = useParams<{ id: string }>();
  const callId = params.id;

  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canCrm = hasPermission("crm:read");
  const canRecRead = hasPermission("recording:read");
  const canAiRead = hasPermission("ai:read");
  const canAiReview = hasPermission("ai:review");

  const audioRef = React.useRef<HTMLAudioElement>(null);

  const [call, setCall] = React.useState<CallRecord | null>(null);
  const [intelligence, setIntelligence] = React.useState<RecordingIntelligence | null>(null);
  const [playbackUrl, setPlaybackUrl] = React.useState<string | null>(null);
  const [highlightedSegments, setHighlightedSegments] = React.useState<Set<string>>(new Set());
  const [transcriptQuery, setTranscriptQuery] = React.useState("");

  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [editSegId, setEditSegId] = React.useState<string | null>(null);
  const [editSegText, setEditSegText] = React.useState("");
  const [editSegReason, setEditSegReason] = React.useState("");
  const [savingEdit, setSavingEdit] = React.useState(false);

  const load = React.useCallback(async () => {
    if (!canCrm) return;
    setLoading(true);
    setError(null);
    try {
      const c = await apiFetch<CallRecord>(`/api/v1/calls/${callId}?include_timeline=true`);
      setCall(c);

      if (c.recording_id && canAiRead) {
        try {
          const intel = await apiFetch<RecordingIntelligence>(
            `/api/v1/ai/recordings/${c.recording_id}/intelligence`,
          );
          setIntelligence(intel);
        } catch {
          setIntelligence(null);
        }
      }

      if (c.recording_id && canRecRead) {
        try {
          const pb = await apiFetch<{ playback_url: string }>(
            `/api/v1/recordings/${c.recording_id}/playback-url`,
          );
          const url = pb.playback_url.startsWith("http")
            ? pb.playback_url
            : `${API_BASE_URL}${pb.playback_url}`;
          setPlaybackUrl(url);
        } catch {
          setPlaybackUrl(null);
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load call detail.");
    } finally {
      setLoading(false);
    }
  }, [callId, canCrm, canAiRead, canRecRead]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const jumpToTimestamp = (startMs: number | null) => {
    if (startMs === null || !audioRef.current) return;
    audioRef.current.currentTime = startMs / 1000;
    void audioRef.current.play().catch(() => {});
  };

  const copyTranscript = () => {
    if (!intelligence?.transcript) return;
    const text = intelligence.transcript.segments
      .map((s) => `[${formatMs(s.start_ms)}] ${s.speaker_label ?? "Speaker"}: ${s.corrected_text ?? s.text}`)
      .join("\n");
    void navigator.clipboard?.writeText(text);
    pushToast({ tone: "info", title: "Transcript copied" });
  };

  const handleSaveCorrection = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editSegId) return;
    setSavingEdit(true);
    try {
      await apiFetch(`/api/v1/ai/segments/${editSegId}/correction`, {
        method: "PATCH",
        body: {
          corrected_text: editSegText.trim(),
          reason: editSegReason.trim() || undefined,
        },
      });
      pushToast({
        tone: "success",
        title: "Transcript correction saved",
        description: "Human corrections are preserved across AI reruns.",
      });
      setEditSegId(null);
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Correction failed",
        description: err instanceof Error ? err.message : "Could not save correction.",
      });
    } finally {
      setSavingEdit(false);
    }
  };

  const visibleSegments = React.useMemo(() => {
    const segs = intelligence?.transcript?.segments ?? [];
    if (!transcriptQuery.trim()) return segs;
    const q = transcriptQuery.trim().toLowerCase();
    return segs.filter((s) =>
      (s.corrected_text ?? s.text).toLowerCase().includes(q) ||
      (s.speaker_label ?? "").toLowerCase().includes(q),
    );
  }, [intelligence, transcriptQuery]);

  if (!canCrm) return <PermissionDenied />;

  return (
    <div className="space-y-4">
      <Link
        href="/calls"
        className="inline-flex items-center gap-1 text-[12px] font-medium text-[var(--dn-color-text-secondary)] hover:text-[var(--dn-color-text-strong)]"
      >
        <ArrowLeft className="h-3.5 w-3.5" />
        Back to calls
      </Link>

      <PageHeader
        title={call ? `Call Intelligence · ${call.normalized_phone || call.phone_number}` : "Call Intelligence"}
        description={call ? `${call.direction} · ${formatDateTime(call.occurred_at)}` : undefined}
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

      {error && <ErrorPanel message={error} onRetry={() => void load()} />}

      {loading ? (
        <Card>
          <Skeleton className="h-28 w-full" />
        </Card>
      ) : call ? (
        <div className="grid gap-3 lg:grid-cols-12">
          {/* Left: Metadata + Audio + AI Insights */}
          <div className="space-y-3 lg:col-span-5">
            <Card>
              <CardHeader>
                <CardTitle>Call Metadata</CardTitle>
                <Badge tone="info">{call.source}</Badge>
              </CardHeader>
              <dl className="space-y-1.5 text-[12.5px]">
                <div className="flex justify-between">
                  <dt className="text-[var(--dn-color-text-secondary)]">Duration</dt>
                  <dd className="dn-tabular font-medium text-[var(--dn-color-text-strong)]">
                    {formatDurationSeconds(call.duration_seconds)}
                  </dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-[var(--dn-color-text-secondary)]">Recording State</dt>
                  <dd className="font-medium text-[var(--dn-color-text-strong)]">
                    {call.recording_processing_state ?? "No recording"}
                  </dd>
                </div>
              </dl>

              {playbackUrl && (
                <div className="mt-3 border-t border-[var(--dn-color-divider)] pt-3">
                  <div className="mb-1.5 flex items-center gap-1.5 text-[12px] font-medium text-[var(--dn-color-text-strong)]">
                    <Volume2 className="h-3.5 w-3.5 text-[var(--dn-color-sidebar)]" />
                    Synced Audio Player
                  </div>
                  <audio ref={audioRef} controls src={playbackUrl} className="w-full" preload="none" />
                </div>
              )}
            </Card>

            <Card>
              <CardHeader>
                <div>
                  <CardTitle className="flex items-center gap-1.5">
                    <Bot className="h-4 w-4 text-[var(--dn-color-primary)]" />
                    AI Insights &amp; Evidence
                  </CardTitle>
                  <CardDescription>
                    Click evidence links to highlight transcript turns
                  </CardDescription>
                </div>
              </CardHeader>

              {!call.recording_id ? (
                <EmptyState
                  title="No recording attached"
                  description="AI analysis is only available when an authorized recording is uploaded and processed."
                />
              ) : !intelligence || intelligence.insights.length === 0 ? (
                <EmptyState
                  title="No insights generated yet"
                  description={`Current state: ${intelligence?.processing_state ?? call.recording_processing_state ?? "pending"}.`}
                />
              ) : (
                <ul className="space-y-2.5">
                  {intelligence.insights.map((ins) => (
                    <li
                      key={ins.id}
                      className="rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-3"
                    >
                      <div className="mb-1 flex flex-wrap items-center justify-between gap-1.5">
                        <Badge tone="primary">{ins.insight_type}</Badge>
                        {ins.is_human_verified ? (
                          <Badge tone="success" icon={<CheckCircle2 className="h-3 w-3" />}>
                            Human verified
                          </Badge>
                        ) : (
                          <Badge tone="neutral">AI · {ins.confidence_label}</Badge>
                        )}
                      </div>
                      <p className="text-[12.5px] text-[var(--dn-color-text-strong)]">
                        {ins.human_override_text || ins.content_text}
                      </p>
                      {ins.evidence_segment_ids.length > 0 && (
                        <button
                          type="button"
                          onClick={() => setHighlightedSegments(new Set(ins.evidence_segment_ids))}
                          className="mt-1.5 text-[11px] font-medium text-[var(--dn-color-primary)] hover:underline"
                        >
                          Jump to {ins.evidence_segment_ids.length} evidence segment(s)
                        </button>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </Card>
          </div>

          {/* Right: Two-Speaker Chat-Bubble Transcript */}
          <div className="lg:col-span-7">
            <Card>
              <CardHeader>
                <div>
                  <CardTitle>Speaker Transcript</CardTitle>
                  <CardDescription>
                    Click timestamps to seek audio · Edit any turn to save human corrections
                  </CardDescription>
                </div>
                {intelligence?.transcript && (
                  <Button
                    size="sm"
                    variant="secondary"
                    leftIcon={<Copy className="h-3.5 w-3.5" />}
                    onClick={copyTranscript}
                  >
                    Copy
                  </Button>
                )}
              </CardHeader>

              {intelligence?.transcript && (
                <div className="relative mb-3">
                  <Search className="pointer-events-none absolute top-2.5 left-3 h-3.5 w-3.5 text-[var(--dn-color-text-secondary)]" />
                  <input
                    type="search"
                    aria-label="Search transcript"
                    value={transcriptQuery}
                    onChange={(e) => setTranscriptQuery(e.target.value)}
                    placeholder="Search transcript..."
                    className="h-8 w-full rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] pr-3 pl-8 text-[12.5px]"
                  />
                </div>
              )}

              {!intelligence?.transcript ? (
                <EmptyState
                  title="Transcript unavailable"
                  description="No transcript has been produced for this call yet."
                />
              ) : (
                <div className="space-y-2.5">
                  {visibleSegments.map((seg) => {
                    const isCustomer = (seg.speaker_label ?? "").toLowerCase().includes("customer");
                    const isHighlighted = highlightedSegments.has(seg.id);
                    return (
                      <div
                        key={seg.id}
                        className={cn(
                          "flex flex-col",
                          isCustomer ? "items-end" : "items-start",
                        )}
                      >
                        <div
                          className={cn(
                            "max-w-[88%] rounded-[11px] border px-3.5 py-2.5",
                            isCustomer
                              ? "border-[rgb(189_121_69/35%)] bg-[var(--dn-color-warning-subtle)]"
                              : "border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)]",
                            isHighlighted && "ring-2 ring-[var(--dn-color-primary)]",
                          )}
                        >
                          <div className="mb-1 flex flex-wrap items-center justify-between gap-2">
                            <div className="flex items-center gap-1.5">
                              <span className="text-[11px] font-semibold text-[var(--dn-color-text-strong)]">
                                {seg.speaker_label || "Speaker"}
                              </span>
                              <button
                                type="button"
                                onClick={() => jumpToTimestamp(seg.start_ms)}
                                className="dn-tabular rounded bg-white px-1.5 py-0.5 text-[10.5px] font-medium text-[var(--dn-color-primary)] hover:underline"
                              >
                                {formatMs(seg.start_ms)}
                              </button>
                              {seg.is_uncertain && <Badge tone="warning">Uncertain</Badge>}
                              {seg.corrected_text && <Badge tone="success">Corrected</Badge>}
                            </div>
                            {canAiReview && (
                              <button
                                type="button"
                                onClick={() => {
                                  setEditSegId(seg.id);
                                  setEditSegText(seg.corrected_text ?? seg.text);
                                  setEditSegReason("");
                                }}
                                aria-label="Correct transcript segment"
                                className="inline-flex items-center gap-1 text-[11px] font-medium text-[var(--dn-color-primary)] hover:underline"
                              >
                                <Edit3 className="h-3 w-3" />
                                Edit
                              </button>
                            )}
                          </div>
                          <p className="text-[13px] text-[var(--dn-color-text-primary)]">
                            {seg.corrected_text ?? seg.text}
                          </p>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </Card>
          </div>
        </div>
      ) : null}

      <Dialog
        open={Boolean(editSegId)}
        onClose={() => setEditSegId(null)}
        title="Correct transcript segment"
        description="Human corrections are stored separately and survive AI re-processing."
      >
        <form onSubmit={handleSaveCorrection} className="space-y-3">
          <Textarea
            label="Corrected text"
            required
            value={editSegText}
            onChange={(e) => setEditSegText(e.target.value)}
          />
          <Input
            label="Reason (optional)"
            value={editSegReason}
            onChange={(e) => setEditSegReason(e.target.value)}
            placeholder="Corrected customer name / price"
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setEditSegId(null)}>Cancel</Button>
            <Button type="submit" loading={savingEdit}>Save correction</Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
