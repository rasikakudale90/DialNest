"use client";

import * as React from "react";
import { apiFetch } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/AuthContext";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input, Select } from "@/components/ui/Input";
import { PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

const ACTION_CLASSES = [
  { key: "read_only_analysis", label: "Read-only Call Analysis & Summaries" },
  { key: "internal_draft", label: "Internal Follow-up & Task Drafts" },
  { key: "crm_update", label: "CRM Field & Lead Updates" },
  { key: "external_message", label: "External Customer Messages" },
];

export default function AiPolicySettingsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canManage = hasPermission("ai:policy_manage");

  const [actionClass, setActionClass] = React.useState("crm_update");
  const [autonomyMode, setAutonomyMode] = React.useState("review_required");
  const [threshold, setThreshold] = React.useState("0.75");
  const [saving, setSaving] = React.useState(false);

  const loadSelected = React.useCallback(async () => {
    if (!canManage) return;
    try {
      const res = await apiFetch<{ autonomy_mode: string; confidence_threshold?: number }>(
        `/api/v1/ai/autonomy-policies/${actionClass}`,
      );
      setAutonomyMode(res.autonomy_mode);
      if (typeof res.confidence_threshold === "number") {
        setThreshold(String(res.confidence_threshold));
      }
    } catch {
      // Fallback to defaults if not configured yet
    }
  }, [canManage, actionClass]);

  React.useEffect(() => {
    void loadSelected();
  }, [loadSelected]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await apiFetch("/api/v1/ai/autonomy-policies", {
        method: "PUT",
        body: {
          action_class: actionClass,
          autonomy_mode: autonomyMode,
          confidence_threshold: Number(threshold),
        },
      });
      pushToast({ tone: "success", title: "AI autonomy policy updated" });
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Save failed",
        description: err instanceof Error ? err.message : "Could not update policy.",
      });
    } finally {
      setSaving(false);
    }
  };

  if (!canManage) return <PermissionDenied />;

  return (
    <div className="space-y-4">
      <PageHeader
        title="AI Autonomy & Review Policy"
        description="Configure human-in-the-loop approval gates and confidence thresholds per action class."
      />
      <Card className="max-w-xl">
        <CardHeader>
          <div>
            <CardTitle>Action-Class Policy</CardTitle>
            <CardDescription>
              Consequential CRM updates default to human review unless explicitly configured.
            </CardDescription>
          </div>
        </CardHeader>
        <form onSubmit={handleSave} className="space-y-3">
          <Select label="Action Class" value={actionClass} onChange={(e) => setActionClass(e.target.value)}>
            {ACTION_CLASSES.map((c) => (
              <option key={c.key} value={c.key}>
                {c.label}
              </option>
            ))}
          </Select>
          <Select label="Autonomy Mode" value={autonomyMode} onChange={(e) => setAutonomyMode(e.target.value)}>
            <option value="review_required">Review Required (Human Approval Queue)</option>
            <option value="auto_if_confident">Auto if Confident</option>
            <option value="disabled">Disabled</option>
          </Select>
          <Input
            label="Confidence Threshold (0.0 – 1.0)"
            type="number"
            min="0"
            max="1"
            step="0.05"
            value={threshold}
            onChange={(e) => setThreshold(e.target.value)}
          />
          <Button type="submit" loading={saving}>Save policy</Button>
        </form>
      </Card>
    </div>
  );
}
