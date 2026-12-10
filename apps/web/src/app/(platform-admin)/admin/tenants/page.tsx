"use client";

import * as React from "react";
import { apiFetch } from "@/lib/api/client";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { Badge } from "@/components/ui/Badge";

interface PlatformOrg {
  id: string;
  name: string;
  slug: string;
  lifecycle_state: string;
  member_count?: number;
}

export default function PlatformTenantsPage() {
  const [orgs, setOrgs] = React.useState<PlatformOrg[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const load = React.useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiFetch<PlatformOrg[] | { items: PlatformOrg[] }>(
        "/api/v1/platform/organizations",
        { skipOrgHeader: true },
      );
      setOrgs(Array.isArray(data) ? data : data.items ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load platform organizations.");
    } finally {
      setLoading(false);
    }
  }, []);

  React.useEffect(() => {
    void load();
  }, [load]);

  const columns: DataTableColumn<PlatformOrg>[] = [
    {
      key: "name",
      header: "Organization",
      render: (r) => (
        <div>
          <p className="font-medium text-[var(--dn-color-text-strong)]">{r.name}</p>
          <p className="text-[11px] text-[var(--dn-color-text-secondary)]">/{r.slug}</p>
        </div>
      ),
    },
    {
      key: "lifecycle",
      header: "Lifecycle",
      render: (r) => (
        <Badge tone={r.lifecycle_state === "active" ? "success" : "warning"}>
          {r.lifecycle_state}
        </Badge>
      ),
    },
    {
      key: "members",
      header: "Members",
      align: "right",
      render: (r) => r.member_count ?? "—",
    },
  ];

  return (
    <div>
      <PageHeader
        title="Tenant Organizations"
        description="Platform-level tenant lifecycle and capacity visibility."
      />
      <DataTable
        columns={columns}
        rows={orgs}
        rowKey={(r) => r.id}
        loading={loading}
        error={error}
        onRetry={() => void load()}
        emptyTitle="No tenant organizations"
        emptyDescription="Organizations created on the platform will appear here."
      />
    </div>
  );
}
