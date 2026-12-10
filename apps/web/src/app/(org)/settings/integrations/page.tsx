"use client";

import * as React from "react";
import { apiFetch } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/AuthContext";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Tabs } from "@/components/ui/Tabs";
import { Input } from "@/components/ui/Input";
import { PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

interface IntegrationItem {
  provider: string;
  display_name: string;
  is_enabled: boolean;
  webhook_key_id?: string | null;
}

export default function IntegrationsSettingsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canManage = hasPermission("integration:manage");

  const [tab, setTab] = React.useState<"connections" | "developers">("connections");
  const [items, setItems] = React.useState<IntegrationItem[]>([]);
  const [provider, setProvider] = React.useState("generic_hmac");
  const [displayName, setDisplayName] = React.useState("Custom Cloud Telephony");
  const [saving, setSaving] = React.useState(false);

  const load = React.useCallback(async () => {
    if (!canManage) return;
    try {
      const res = await apiFetch<IntegrationItem[]>("/api/v1/integrations/telephony");
      setItems(res);
    } catch {
      setItems([]);
    }
  }, [canManage]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await apiFetch(`/api/v1/integrations/telephony/${encodeURIComponent(provider.trim())}`, {
        method: "PUT",
        body: {
          display_name: displayName.trim(),
          is_enabled: true,
          config: {},
        },
      });
      pushToast({ tone: "success", title: "Integration saved" });
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Failed",
        description: err instanceof Error ? err.message : "Could not save integration.",
      });
    } finally {
      setSaving(false);
    }
  };

  if (!canManage) return <PermissionDenied />;

  return (
    <div className="space-y-4">
      <PageHeader
        title="Integrations & Webhooks"
        description="Signed HMAC-SHA256 cloud telephony receivers and developer verification spec."
      />

      <Tabs
        activeId={tab}
        onChange={(id) => setTab(id as typeof tab)}
        items={[
          { id: "connections", label: "Connections", count: items.length },
          { id: "developers", label: "Developers (HMAC Spec)" },
        ]}
      />

      {tab === "connections" ? (
        <div className="grid gap-3 lg:grid-cols-12">
          <Card className="lg:col-span-7">
            <CardHeader>
              <div>
                <CardTitle>Configured Telephony Connectors</CardTitle>
                <CardDescription>
                  Specific vendor OAuth wizards await pilot vendor selection.
                </CardDescription>
              </div>
            </CardHeader>
            {items.length === 0 ? (
              <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
                No telephony connectors enabled yet. Register a signed webhook provider on the right.
              </p>
            ) : (
              <ul className="divide-y divide-[var(--dn-color-divider)]">
                {items.map((i) => (
                  <li key={i.provider} className="flex items-center justify-between py-2.5">
                    <div>
                      <p className="font-medium text-[var(--dn-color-text-strong)]">{i.display_name}</p>
                      <p className="text-[11px] text-[var(--dn-color-text-secondary)]">{i.provider}</p>
                    </div>
                    <Badge tone={i.is_enabled ? "success" : "neutral"}>
                      {i.is_enabled ? "Enabled" : "Disabled"}
                    </Badge>
                  </li>
                ))}
              </ul>
            )}
          </Card>

          <Card className="lg:col-span-5">
            <CardHeader>
              <CardTitle>Add / Enable Provider</CardTitle>
            </CardHeader>
            <form onSubmit={handleSave} className="space-y-3">
              <Input label="Provider Slug" required value={provider} onChange={(e) => setProvider(e.target.value)} />
              <Input label="Display Name" required value={displayName} onChange={(e) => setDisplayName(e.target.value)} />
              <Button type="submit" size="sm" loading={saving}>Enable connector</Button>
            </form>
          </Card>
        </div>
      ) : (
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Inbound Telephony Webhook Specification</CardTitle>
              <CardDescription>
                Endpoint: <code>POST /api/v1/integrations/telephony/&#123;provider&#125;/webhook</code>
              </CardDescription>
            </div>
          </CardHeader>
          <div className="space-y-2 text-[12.5px] text-[var(--dn-color-text-primary)]">
            <p>
              All inbound webhooks require <code>X-Signature-256</code> (HMAC-SHA256 over{" "}
              <code>timestamp.raw_body</code>) and <code>X-Webhook-Timestamp</code> within a ±300s
              replay window, plus <code>external_event_id</code> idempotency.
            </p>
          </div>
        </Card>
      )}
    </div>
  );
}
