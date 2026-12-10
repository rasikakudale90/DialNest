"use client";

import * as React from "react";
import { Plus } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/AuthContext";
import { formatDateTime } from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

interface AuditEvent {
  id: string;
  action: string;
  resource_type: string;
  occurred_at: string;
}

interface ExcludedNumber {
  id: string;
  phone_number: string;
  normalized_phone: string;
  reason?: string | null;
}

export default function GovernanceSettingsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canAudit = hasPermission("governance:audit_read");
  const canRetention = hasPermission("governance:retention_manage");
  const canCrmWrite = hasPermission("crm:write");

  const [auditEvents, setAuditEvents] = React.useState<AuditEvent[]>([]);
  const [excluded, setExcluded] = React.useState<ExcludedNumber[]>([]);
  const [newPhone, setNewPhone] = React.useState("");
  const [newReason, setNewReason] = React.useState("");
  const [addingPhone, setAddingPhone] = React.useState(false);

  const load = React.useCallback(async () => {
    if (canAudit) {
      const aud = await apiFetch<{ items: AuditEvent[] }>("/api/v1/audit-events?limit=25").catch(() => ({
        items: [],
      }));
      setAuditEvents(aud.items ?? []);
    }
    const ex = await apiFetch<ExcludedNumber[]>("/api/v1/crm/excluded-numbers").catch(() => []);
    setExcluded(ex);
  }, [canAudit]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const handleExclude = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newPhone.trim()) return;
    setAddingPhone(true);
    try {
      await apiFetch("/api/v1/crm/excluded-numbers", {
        method: "POST",
        body: { phone_number: newPhone.trim(), reason: newReason.trim() || undefined },
      });
      pushToast({ tone: "success", title: "Number excluded from analytics & sync" });
      setNewPhone("");
      setNewReason("");
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Failed",
        description: err instanceof Error ? err.message : "Could not exclude number.",
      });
    } finally {
      setAddingPhone(false);
    }
  };

  if (!canAudit && !canRetention) return <PermissionDenied />;

  const auditCols: DataTableColumn<AuditEvent>[] = [
    { key: "action", header: "Action", render: (r) => <Badge tone="neutral">{r.action}</Badge> },
    { key: "resource", header: "Resource", render: (r) => r.resource_type },
    { key: "when", header: "Timestamp", render: (r) => <span className="dn-tabular">{formatDateTime(r.occurred_at)}</span> },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Data Governance, Excluded Numbers & Audit"
        description="Privacy exclusions, retention enforcement, and immutable audit trail."
      />

      <div className="grid gap-3 lg:grid-cols-12">
        <Card className="lg:col-span-5">
          <CardHeader>
            <div>
              <CardTitle>Excluded Phone Numbers</CardTitle>
              <CardDescription>
                Exclude personal or internal numbers from call reporting and sync.
              </CardDescription>
            </div>
          </CardHeader>

          {canCrmWrite && (
            <form onSubmit={handleExclude} className="mb-4 space-y-2.5">
              <Input label="Phone Number" required value={newPhone} onChange={(e) => setNewPhone(e.target.value)} placeholder="+91 98765 00000" />
              <Input label="Reason (optional)" value={newReason} onChange={(e) => setNewReason(e.target.value)} placeholder="Personal / HR" />
              <Button type="submit" size="sm" loading={addingPhone} leftIcon={<Plus className="h-3.5 w-3.5" />}>
                Exclude number
              </Button>
            </form>
          )}

          {excluded.length === 0 ? (
            <p className="text-[12px] text-[var(--dn-color-text-secondary)]">No excluded numbers configured.</p>
          ) : (
            <ul className="divide-y divide-[var(--dn-color-divider)] text-[12.5px]">
              {excluded.map((item) => (
                <li key={item.id} className="flex items-center justify-between py-2">
                  <span className="dn-tabular font-medium text-[var(--dn-color-text-strong)]">
                    {item.normalized_phone || item.phone_number}
                  </span>
                  <span className="text-[11.5px] text-[var(--dn-color-text-secondary)]">
                    {item.reason || "Excluded"}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <div className="lg:col-span-7">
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
      </div>
    </div>
  );
}
