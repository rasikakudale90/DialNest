"use client";

import * as React from "react";
import { Check, X } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { AiApprovalItem } from "@/lib/api/calls-types";
import { useAuth } from "@/lib/auth/AuthContext";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState, ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";
import { Skeleton } from "@/components/feedback/Skeleton";
import { useToast } from "@/components/feedback/Toast";

export default function AiApprovalsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canReview = hasPermission("ai:review");

  const [items, setItems] = React.useState<AiApprovalItem[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const load = React.useCallback(async () => {
    if (!canReview) return;
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<AiApprovalItem[] | { items: AiApprovalItem[] }>(
        "/api/v1/ai/approvals",
      );
      setItems(Array.isArray(res) ? res : res.items ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load AI approval queue.");
    } finally {
      setLoading(false);
    }
  }, [canReview]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const decide = async (itemId: string, decision: "approve" | "reject") => {
    try {
      await apiFetch(`/api/v1/ai/approvals/${itemId}/decision`, {
        method: "POST",
        body: { decision },
      });
      pushToast({ tone: "success", title: `Proposal ${decision}d` });
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Decision failed",
        description: err instanceof Error ? err.message : "Unable to submit decision.",
      });
    }
  };

  if (!canReview) return <PermissionDenied />;

  return (
    <div className="space-y-4">
      <PageHeader
        title="AI Approval Queue"
        description="Human review gate before AI-proposed CRM updates or tasks take effect."
      />

      {error && <ErrorPanel message={error} onRetry={() => void load()} />}

      {loading ? (
        <Card>
          <Skeleton className="h-24 w-full" />
        </Card>
      ) : items.length === 0 ? (
        <Card>
          <EmptyState
            title="No pending AI proposals"
            description="Proposed CRM updates and follow-ups awaiting human approval will appear here."
          />
        </Card>
      ) : (
        <div className="grid gap-3 md:grid-cols-2">
          {items.map((item) => (
            <Card key={item.id}>
              <CardHeader>
                <div>
                  <CardTitle>{item.action_class}</CardTitle>
                  <CardDescription>
                    Status: {item.status}
                    {item.confidence !== null ? ` · Confidence ${Math.round(item.confidence * 100)}%` : ""}
                  </CardDescription>
                </div>
                <Badge tone={item.status === "pending" ? "warning" : "neutral"}>
                  {item.status}
                </Badge>
              </CardHeader>

              <pre className="dn-native-scroll mb-3 max-h-40 overflow-auto rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-2.5 text-[11.5px] text-[var(--dn-color-text-primary)]">
                {JSON.stringify(item.proposed_payload, null, 2)}
              </pre>

              {item.status === "pending" && (
                <div className="flex justify-end gap-2">
                  <Button
                    size="sm"
                    variant="secondary"
                    leftIcon={<X className="h-3.5 w-3.5" />}
                    onClick={() => void decide(item.id, "reject")}
                  >
                    Reject
                  </Button>
                  <Button
                    size="sm"
                    leftIcon={<Check className="h-3.5 w-3.5" />}
                    onClick={() => void decide(item.id, "approve")}
                  >
                    Approve
                  </Button>
                </div>
              )}
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
