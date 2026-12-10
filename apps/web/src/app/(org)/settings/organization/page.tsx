"use client";

import * as React from "react";
import { apiFetch } from "@/lib/api/client";
import { OrganizationDetail } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { formatDateTime } from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { Tabs } from "@/components/ui/Tabs";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Badge } from "@/components/ui/Badge";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

interface AuditEvent {
  id: string;
  action: string;
  resource_type: string;
  occurred_at: string;
}

interface IntegrationItem {
  provider: string;
  display_name: string;
  is_enabled: boolean;
}

export default function OrganizationSettingsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canOrgRead = hasPermission("org:read");
  const canOrgUpdate = hasPermission("org:update");
  const canAudit = hasPermission("governance:audit_read");
  const canRetention = hasPermission("governance:retention_manage");
  const canIntegrations = hasPermission("integration:manage");

  const [tab, setTab] = React.useState<"general" | "integrations" | "governance">("general");
  const [org, setOrg] = React.useState<OrganizationDetail | null>(null);
  const [timezone, setTimezone] = React.useState("Asia/Kolkata");
  const [locale, setLocale] = React.useState("en-IN");
  const [savingOrg, setSavingOrg] = React.useState(false);

  const [integrations, setIntegrations] = React.useState<IntegrationItem[]>([]);
  const [auditEvents, setAuditEvents] = React.useState<AuditEvent[]>([]);
  const [recordingDays, setRecordingDays] = React.useState("90");
  const [transcriptDays, setTranscriptDays] = React.useState("180");
  const [error, setError] = React.useState<string | null>(null);

  const load = React.useCallback(async () => {
    if (!canOrgRead) return;
    setError(null);
    try {
      const current = await apiFetch<OrganizationDetail>("/api/v1/organizations/current");
      setOrg(current);
      setTimezone(current.timezone);
      setLocale(current.locale);

      if (canIntegrations) {
        const ints = await apiFetch<IntegrationItem[]>("/api/v1/integrations/telephony").catch(() => []);
        setIntegrations(ints);
      }
      if (canAudit) {
        const aud = await apiFetch<{ items: AuditEvent[] }>("/api/v1/audit-events?limit=25").catch(() => ({
          items: [],
        }));
        setAuditEvents(aud.items ?? []);
      }
      if (canRetention) {
        const pol = await apiFetch<{ recording_retention_days: number; transcript_retention_days: number }>(
          "/api/v1/governance/retention-policy",
        ).catch(() => null);
        if (pol) {
          setRecordingDays(String(pol.recording_retention_days));
          setTranscriptDays(String(pol.transcript_retention_days));
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load settings.");
    }
  }, [canOrgRead, canIntegrations, canAudit, canRetention]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const handleSaveOrg = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingOrg(true);
    try {
      await apiFetch("/api/v1/organizations/current", {
        method: "PATCH",
        body: { timezone, locale },
      });
      pushToast({ tone: "success", title: "Organization settings updated" });
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Update failed",
        description: err instanceof Error ? err.message : "Unable to update settings.",
      });
    } finally {
      setSavingOrg(false);
    }
  };

  const handleSaveRetention = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/api/v1/governance/retention-policy", {
        method: "PUT",
        body: {
          recording_retention_days: Number(recordingDays),
          transcript_retention_days: Number(transcriptDays),
        },
      });
      pushToast({ tone: "success", title: "Retention policy saved" });
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Failed",
        description: err instanceof Error ? err.message : "Could not save retention policy.",
      });
    }
  };

  if (!canOrgRead) return <PermissionDenied />;

  const auditCols: DataTableColumn<AuditEvent>[] = [
    { key: "action", header: "Action", render: (r) => <Badge tone="neutral">{r.action}</Badge> },
    { key: "resource", header: "Resource", render: (r) => r.resource_type },
    { key: "when", header: "Timestamp", render: (r) => <span className="dn-tabular">{formatDateTime(r.occurred_at)}</span> },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Organization Settings"
        description="Configure locale, device connect code, integrations, retention, and audit logs."
      />

      {error && <ErrorPanel message={error} onRetry={() => void load()} />}

      <Tabs
        activeId={tab}
        onChange={(id) => setTab(id as typeof tab)}
        items={[
          { id: "general", label: "General" },
          ...(canIntegrations ? [{ id: "integrations", label: "Integrations" }] : []),
          ...(canAudit || canRetention ? [{ id: "governance", label: "Governance & Audit" }] : []),
        ]}
      />

      {tab === "general" && (
        <Card className="max-w-xl">
          <CardHeader>
            <div>
              <CardTitle>{org?.name ?? "Organization"}</CardTitle>
              <CardDescription>
                Android Device Connect Code:{" "}
                <strong className="dn-tabular text-[var(--dn-color-text-strong)]">
                  {org?.device_connect_code ?? "—"}
                </strong>
              </CardDescription>
            </div>
          </CardHeader>
          <form onSubmit={handleSaveOrg} className="space-y-3">
            <Input label="Timezone" value={timezone} onChange={(e) => setTimezone(e.target.value)} disabled={!canOrgUpdate} />
            <Input label="Locale" value={locale} onChange={(e) => setLocale(e.target.value)} disabled={!canOrgUpdate} />
            {canOrgUpdate && (
              <Button type="submit" size="sm" loading={savingOrg}>
                Save organization
              </Button>
            )}
          </form>
        </Card>
      )}

      {tab === "integrations" && (
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Cloud Telephony Connectors</CardTitle>
              <CardDescription>
                Signed HMAC webhook receivers; vendor-specific connectors await pilot selection.
              </CardDescription>
            </div>
          </CardHeader>
          {integrations.length === 0 ? (
            <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
              No telephony providers configured yet.
            </p>
          ) : (
            <ul className="divide-y divide-[var(--dn-color-divider)]">
              {integrations.map((item) => (
                <li key={item.provider} className="flex items-center justify-between py-2.5">
                  <span className="font-medium text-[var(--dn-color-text-strong)]">{item.display_name}</span>
                  <Badge tone={item.is_enabled ? "success" : "neutral"}>
                    {item.is_enabled ? "Enabled" : "Disabled"}
                  </Badge>
                </li>
              ))}
            </ul>
          )}
        </Card>
      )}

      {tab === "governance" && (
        <div className="space-y-4">
          {canRetention && (
            <Card className="max-w-xl">
              <CardHeader>
                <CardTitle>Retention Policy</CardTitle>
              </CardHeader>
              <form onSubmit={handleSaveRetention} className="grid gap-3 sm:grid-cols-2">
                <Input label="Recording Retention (days)" type="number" min="1" value={recordingDays} onChange={(e) => setRecordingDays(e.target.value)} />
                <Input label="Transcript Retention (days)" type="number" min="1" value={transcriptDays} onChange={(e) => setTranscriptDays(e.target.value)} />
                <div className="sm:col-span-2">
                  <Button type="submit" size="sm">Update retention policy</Button>
                </div>
              </form>
            </Card>
          )}
          {canAudit && (
            <DataTable
              columns={auditCols}
              rows={auditEvents}
              rowKey={(r) => r.id}
              emptyTitle="No audit events"
              emptyDescription="Security and governance events will appear here."
            />
          )}
        </div>
      )}
    </div>
  );
}
