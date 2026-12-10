"use client";

import * as React from "react";
import Link from "next/link";
import { ArrowUpRight, MessageCircle, Phone, Volume2 } from "lucide-react";
import { API_BASE_URL, apiFetch } from "@/lib/api/client";
import { CallRecord } from "@/lib/api/calls-types";
import { formatDateTime, formatDurationSeconds } from "@/lib/formatting/formatters";
import { SlideOverDrawer } from "@/components/ui/SlideOverDrawer";
import { Badge } from "@/components/ui/Badge";
import { Tabs } from "@/components/ui/Tabs";

export interface ContactTimelineDrawerProps {
  open: boolean;
  onClose: () => void;
  selectedCall: CallRecord | null;
  allCalls: CallRecord[];
  canPlayback: boolean;
}

export function ContactTimelineDrawer({
  open,
  onClose,
  selectedCall,
  allCalls,
  canPlayback,
}: ContactTimelineDrawerProps) {
  const [filter, setFilter] = React.useState<"all" | "connected" | "not_connected" | "recorded">("all");
  const [playbackUrl, setPlaybackUrl] = React.useState<string | null>(null);

  const phoneKey = selectedCall?.normalized_phone || selectedCall?.phone_number || "";

  const relatedCalls = React.useMemo(() => {
    if (!selectedCall) return [];
    return allCalls.filter(
      (c) => (c.normalized_phone || c.phone_number) === phoneKey,
    );
  }, [allCalls, phoneKey, selectedCall]);

  const filteredCalls = React.useMemo(() => {
    if (filter === "connected") return relatedCalls.filter((c) => (c.duration_seconds ?? 0) > 0);
    if (filter === "not_connected") return relatedCalls.filter((c) => (c.duration_seconds ?? 0) === 0);
    if (filter === "recorded") return relatedCalls.filter((c) => Boolean(c.recording_id));
    return relatedCalls;
  }, [relatedCalls, filter]);

  React.useEffect(() => {
    setPlaybackUrl(null);
    if (!open || !selectedCall?.recording_id || !canPlayback) return;
    apiFetch<{ playback_url: string }>(
      `/api/v1/recordings/${selectedCall.recording_id}/playback-url`,
    )
      .then((res) => {
        setPlaybackUrl(
          res.playback_url.startsWith("http")
            ? res.playback_url
            : `${API_BASE_URL}${res.playback_url}`,
        );
      })
      .catch(() => setPlaybackUrl(null));
  }, [open, selectedCall?.recording_id, canPlayback]);

  const connectedCount = relatedCalls.filter((c) => (c.duration_seconds ?? 0) > 0).length;
  const totalDuration = relatedCalls.reduce((sum, c) => sum + (c.duration_seconds ?? 0), 0);
  const hasAnyDuration = relatedCalls.some((c) => c.duration_seconds !== null);
  const cleanDigits = phoneKey.replace(/[^\d]/g, "");

  return (
    <SlideOverDrawer
      open={open}
      onClose={onClose}
      title={phoneKey || "Contact Timeline"}
      subtitle={selectedCall ? `Latest: ${formatDateTime(selectedCall.occurred_at)}` : undefined}
      headerBadge={
        selectedCall ? <Badge tone="info">{selectedCall.disposition || "Open"}</Badge> : undefined
      }
      footer={
        selectedCall ? (
          <>
            <div className="flex items-center gap-2">
              {cleanDigits && (
                <>
                  <a
                    href={`tel:${phoneKey}`}
                    className="inline-flex h-8 items-center gap-1.5 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-3 text-[12px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)]"
                  >
                    <Phone className="h-3.5 w-3.5 text-[var(--dn-color-primary)]" />
                    Call
                  </a>
                  <a
                    href={`https://wa.me/${cleanDigits}`}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex h-8 items-center gap-1.5 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-3 text-[12px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)]"
                  >
                    <MessageCircle className="h-3.5 w-3.5 text-[var(--dn-color-success)]" />
                    WhatsApp
                  </a>
                </>
              )}
            </div>
            <Link
              href={`/calls/${selectedCall.id}/intelligence`}
              className="inline-flex h-8 items-center gap-1 rounded-[var(--dn-radius-control)] bg-[var(--dn-color-primary)] px-3 text-[12px] font-medium text-white hover:bg-[var(--dn-color-primary-hover)]"
            >
              Open Full Report
              <ArrowUpRight className="h-3.5 w-3.5" />
            </Link>
          </>
        ) : undefined
      }
    >
      <div className="space-y-4">
        {/* 4 KPI Summary Strip */}
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
          <div className="rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-2.5">
            <p className="text-[10px] font-semibold text-[var(--dn-color-text-secondary)] uppercase">
              Calls
            </p>
            <p className="dn-tabular mt-0.5 text-[16px] font-bold text-[var(--dn-color-text-strong)]">
              {relatedCalls.length}
            </p>
          </div>
          <div className="rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-2.5">
            <p className="text-[10px] font-semibold text-[var(--dn-color-text-secondary)] uppercase">
              Connected
            </p>
            <p className="dn-tabular mt-0.5 text-[16px] font-bold text-[var(--dn-color-text-strong)]">
              {connectedCount}
            </p>
          </div>
          <div className="rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-2.5">
            <p className="text-[10px] font-semibold text-[var(--dn-color-text-secondary)] uppercase">
              Talk Time
            </p>
            <p className="dn-tabular mt-0.5 text-[14px] font-bold text-[var(--dn-color-text-strong)]">
              {hasAnyDuration ? formatDurationSeconds(totalDuration) : "Unavailable"}
            </p>
          </div>
          <div className="rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-2.5">
            <p className="text-[10px] font-semibold text-[var(--dn-color-text-secondary)] uppercase">
              AI Status
            </p>
            <p className="mt-0.5 truncate text-[12px] font-semibold text-[var(--dn-color-primary)]">
              {selectedCall?.recording_processing_state ?? "No recording"}
            </p>
          </div>
        </div>

        {/* Inline Audio */}
        {playbackUrl && (
          <div className="rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-3">
            <div className="mb-1.5 flex items-center gap-1.5 text-[12px] font-medium text-[var(--dn-color-text-strong)]">
              <Volume2 className="h-3.5 w-3.5 text-[var(--dn-color-sidebar)]" />
              Selected Call Recording
            </div>
            <audio controls src={playbackUrl} className="w-full" preload="none" />
          </div>
        )}

        {/* Filter Pills */}
        <Tabs
          activeId={filter}
          onChange={(id) => setFilter(id as typeof filter)}
          items={[
            { id: "all", label: "All", count: relatedCalls.length },
            { id: "connected", label: "Connected" },
            { id: "not_connected", label: "Not connected" },
            { id: "recorded", label: "With audio" },
          ]}
        />

        {/* Chronological Call List */}
        <ul className="space-y-2">
          {filteredCalls.map((c) => (
            <li
              key={c.id}
              className="rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] p-3"
            >
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Badge tone="neutral">{c.direction}</Badge>
                  <span className="dn-tabular text-[12px] font-medium text-[var(--dn-color-text-strong)]">
                    {formatDurationSeconds(c.duration_seconds)}
                  </span>
                </div>
                <span className="dn-tabular text-[11px] text-[var(--dn-color-text-secondary)]">
                  {formatDateTime(c.occurred_at)}
                </span>
              </div>
              <div className="mt-2 flex items-center justify-between text-[11.5px]">
                <span className="text-[var(--dn-color-text-secondary)]">
                  Source: {c.source}
                </span>
                <Link
                  href={`/calls/${c.id}/intelligence`}
                  className="font-medium text-[var(--dn-color-primary)] hover:underline"
                >
                  View call &amp; AI →
                </Link>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </SlideOverDrawer>
  );
}
