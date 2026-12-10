"use client";

import * as React from "react";
import { apiFetch } from "@/lib/api/client";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { useToast } from "@/components/feedback/Toast";

export default function PlatformSupportAccessPage() {
  const { pushToast } = useToast();
  const [orgId, setOrgId] = React.useState("");
  const [reason, setReason] = React.useState("");
  const [durationMinutes, setDurationMinutes] = React.useState("30");
  const [submitting, setSubmitting] = React.useState(false);

  const handleGrant = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await apiFetch("/api/v1/platform/support-grants", {
        method: "POST",
        skipOrgHeader: true,
        body: {
          organization_id: orgId.trim(),
          reason: reason.trim(),
          duration_minutes: Number(durationMinutes),
        },
      });
      pushToast({ tone: "success", title: "Support grant created" });
      setOrgId("");
      setReason("");
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Failed",
        description: err instanceof Error ? err.message : "Could not issue support grant.",
      });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-4">
      <PageHeader
        title="Support Access Grants"
        description="Time-bounded, reason-coded exceptional support access with immutable audit logging."
      />
      <Card className="max-w-lg">
        <CardHeader>
          <div>
            <CardTitle>Issue Support Grant</CardTitle>
            <CardDescription>All actions under a grant are audited.</CardDescription>
          </div>
        </CardHeader>
        <form onSubmit={handleGrant} className="space-y-3">
          <Input label="Target Organization UUID" required value={orgId} onChange={(e) => setOrgId(e.target.value)} />
          <Input label="Reason" required value={reason} onChange={(e) => setReason(e.target.value)} placeholder="Investigating failed webhook delivery" />
          <Input label="Duration (minutes)" type="number" min="5" max="240" value={durationMinutes} onChange={(e) => setDurationMinutes(e.target.value)} />
          <Button type="submit" loading={submitting}>Create support grant</Button>
        </form>
      </Card>
    </div>
  );
}
