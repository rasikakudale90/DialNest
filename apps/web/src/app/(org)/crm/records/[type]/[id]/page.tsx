"use client";

import * as React from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, MessageSquarePlus } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { TimelineItem } from "@/lib/api/crm-types";
import { useAuth } from "@/lib/auth/AuthContext";
import { formatDateTime } from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input, Textarea } from "@/components/ui/Input";
import { EmptyState, ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";
import { Skeleton } from "@/components/feedback/Skeleton";
import { useToast } from "@/components/feedback/Toast";

export default function RecordTimelinePage() {
  const params = useParams<{ type: string; id: string }>();
  const entityType = params.type;
  const entityId = params.id;

  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canRead = hasPermission("crm:read");
  const canWrite = hasPermission("crm:write");

  const [record, setRecord] = React.useState<Record<string, unknown> | null>(null);
  const [timeline, setTimeline] = React.useState<TimelineItem[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [noteTitle, setNoteTitle] = React.useState("");
  const [noteBody, setNoteBody] = React.useState("");
  const [savingNote, setSavingNote] = React.useState(false);

  const endpointBase: Record<string, string> = {
    lead: `/api/v1/crm/leads/${entityId}`,
    contact: `/api/v1/crm/contacts/${entityId}`,
    account: `/api/v1/crm/accounts/${entityId}`,
    opportunity: `/api/v1/crm/opportunities/${entityId}`,
  };

  const load = React.useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    setError(null);
    try {
      const detailPath = endpointBase[entityType];
      const [rec, tl] = await Promise.all([
        detailPath ? apiFetch<Record<string, unknown>>(detailPath) : Promise.resolve(null),
        apiFetch<TimelineItem[] | { items: TimelineItem[] }>(
          `/api/v1/crm/records/${entityType}/${entityId}/timeline`,
        ),
      ]);
      setRecord(rec);
      setTimeline(Array.isArray(tl) ? tl : tl.items ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load record timeline.");
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [canRead, entityType, entityId]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const handleAddActivity = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!noteBody.trim()) return;
    setSavingNote(true);
    try {
      await apiFetch("/api/v1/crm/activities", {
        method: "POST",
        body: {
          entity_type: entityType,
          entity_id: entityId,
          activity_type: "note",
          title: noteTitle.trim() || "Note",
          description: noteBody.trim(),
        },
      });
      pushToast({ tone: "success", title: "Note logged" });
      setNoteTitle("");
      setNoteBody("");
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Failed to log note",
        description: err instanceof Error ? err.message : "Error saving activity.",
      });
    } finally {
      setSavingNote(false);
    }
  };

  if (!canRead) return <PermissionDenied />;

  const displayName =
    (record?.full_name as string) ||
    (record?.name as string) ||
    (record?.title as string) ||
    `${entityType} ${entityId.slice(0, 8)}`;

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        <Link
          href="/dashboard"
          className="inline-flex items-center gap-1 text-[12px] font-medium text-[var(--dn-color-text-secondary)] hover:text-[var(--dn-color-text-strong)]"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back
        </Link>
      </div>

      <PageHeader
        title={displayName}
        description={`Unified ${entityType} profile and chronological activity timeline.`}
      />

      {error && <ErrorPanel message={error} onRetry={() => void load()} />}

      <div className="grid gap-3 lg:grid-cols-12">
        <div className="space-y-3 lg:col-span-4">
          <Card>
            <CardHeader>
              <CardTitle>Record Details</CardTitle>
              <Badge tone="info">{entityType}</Badge>
            </CardHeader>
            {loading ? (
              <div className="space-y-2">
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-2/3" />
              </div>
            ) : record ? (
              <dl className="space-y-2 text-[12.5px]">
                {Object.entries(record)
                  .filter(([, v]) => v !== null && typeof v !== "object")
                  .slice(0, 10)
                  .map(([k, v]) => (
                    <div key={k} className="flex justify-between gap-2 border-b border-[var(--dn-color-divider)] pb-1 last:border-b-0">
                      <dt className="text-[var(--dn-color-text-secondary)]">{k}</dt>
                      <dd className="dn-tabular truncate font-medium text-[var(--dn-color-text-strong)]">
                        {String(v)}
                      </dd>
                    </div>
                  ))}
              </dl>
            ) : (
              <p className="text-[12px] text-[var(--dn-color-text-secondary)]">No metadata.</p>
            )}
          </Card>

          {canWrite && (
            <Card>
              <CardHeader>
                <div>
                  <CardTitle>Log Note / Activity</CardTitle>
                  <CardDescription>Recorded in immutable timeline</CardDescription>
                </div>
              </CardHeader>
              <form onSubmit={handleAddActivity} className="space-y-2.5">
                <Input
                  label="Subject"
                  value={noteTitle}
                  onChange={(e) => setNoteTitle(e.target.value)}
                  placeholder="Follow-up call summary"
                />
                <Textarea
                  label="Note"
                  required
                  value={noteBody}
                  onChange={(e) => setNoteBody(e.target.value)}
                  placeholder="Customer confirmed pricing review..."
                />
                <Button
                  type="submit"
                  size="sm"
                  loading={savingNote}
                  leftIcon={<MessageSquarePlus className="h-3.5 w-3.5" />}
                >
                  Save note
                </Button>
              </form>
            </Card>
          )}
        </div>

        <div className="lg:col-span-8">
          <Card>
            <CardHeader>
              <div>
                <CardTitle>Chronological Timeline</CardTitle>
                <CardDescription>Calls, stage changes, tasks, and notes</CardDescription>
              </div>
            </CardHeader>
            {loading ? (
              <div className="space-y-2.5">
                <Skeleton className="h-12 w-full" />
                <Skeleton className="h-12 w-full" />
              </div>
            ) : timeline.length === 0 ? (
              <EmptyState
                title="No timeline events yet"
                description="Activities, calls, and stage transitions for this record will appear here."
              />
            ) : (
              <ul className="divide-y divide-[var(--dn-color-divider)]">
                {timeline.map((ev, idx) => (
                  <li key={ev.id ?? idx} className="py-3 first:pt-0 last:pb-0">
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <Badge tone="neutral">{ev.kind}</Badge>
                        <span className="text-[13px] font-medium text-[var(--dn-color-text-strong)]">
                          {ev.title || ev.kind}
                        </span>
                      </div>
                      <span className="dn-tabular text-[11px] text-[var(--dn-color-text-secondary)]">
                        {formatDateTime(ev.occurred_at)}
                      </span>
                    </div>
                    {ev.summary && (
                      <p className="mt-1 text-[12.5px] text-[var(--dn-color-text-primary)]">
                        {ev.summary}
                      </p>
                    )}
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
