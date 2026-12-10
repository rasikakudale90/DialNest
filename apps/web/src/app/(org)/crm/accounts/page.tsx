"use client";

import * as React from "react";
import Link from "next/link";
import { Plus, Search } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { Account } from "@/lib/api/crm-types";
import { PaginatedResponse } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { Pagination } from "@/components/ui/Pagination";
import { Button } from "@/components/ui/Button";
import { Dialog } from "@/components/ui/Dialog";
import { Input } from "@/components/ui/Input";
import { ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

const PAGE_SIZE = 20;

export default function AccountsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canRead = hasPermission("crm:read");
  const canWrite = hasPermission("crm:write");

  const [items, setItems] = React.useState<Account[]>([]);
  const [total, setTotal] = React.useState(0);
  const [page, setPage] = React.useState(1);
  const [search, setSearch] = React.useState("");
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [createOpen, setCreateOpen] = React.useState(false);
  const [name, setName] = React.useState("");
  const [industry, setIndustry] = React.useState("");
  const [website, setWebsite] = React.useState("");
  const [phone, setPhone] = React.useState("");
  const [submitting, setSubmitting] = React.useState(false);
  const [formError, setFormError] = React.useState<string | null>(null);

  const load = React.useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({
        limit: String(PAGE_SIZE),
        offset: String((page - 1) * PAGE_SIZE),
      });
      if (search.trim()) params.set("q", search.trim());
      const res = await apiFetch<PaginatedResponse<Account>>(
        `/api/v1/crm/accounts?${params.toString()}`,
      );
      setItems(res.items);
      setTotal(res.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load accounts.");
    } finally {
      setLoading(false);
    }
  }, [canRead, page, search]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
    setSubmitting(true);
    try {
      await apiFetch<Account>("/api/v1/crm/accounts", {
        method: "POST",
        body: {
          name: name.trim(),
          industry: industry.trim() || undefined,
          website: website.trim() || undefined,
          phone: phone.trim() || undefined,
        },
      });
      pushToast({ tone: "success", title: "Account created" });
      setCreateOpen(false);
      setName("");
      setIndustry("");
      setWebsite("");
      setPhone("");
      void load();
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Could not create account.");
    } finally {
      setSubmitting(false);
    }
  };

  if (!canRead) return <PermissionDenied />;

  const columns: DataTableColumn<Account>[] = [
    {
      key: "name",
      header: "Account",
      render: (r) => (
        <Link
          href={`/crm/records/account/${r.id}`}
          className="font-medium text-[var(--dn-color-text-strong)] hover:text-[var(--dn-color-primary)]"
        >
          {r.name}
        </Link>
      ),
    },
    { key: "industry", header: "Industry", render: (r) => r.industry || "—" },
    { key: "phone", header: "Phone", render: (r) => <span className="dn-tabular">{r.phone || "—"}</span> },
    { key: "website", header: "Website", render: (r) => r.website || "—" },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Accounts"
        description="B2B company accounts linked to contacts and opportunities."
        actions={
          canWrite ? (
            <Button size="sm" leftIcon={<Plus className="h-3.5 w-3.5" />} onClick={() => setCreateOpen(true)}>
              New account
            </Button>
          ) : undefined
        }
      />

      <div className="relative w-full max-w-xs">
        <Search
          className="pointer-events-none absolute top-2.5 left-3 h-4 w-4 text-[var(--dn-color-text-secondary)]"
          aria-hidden="true"
        />
        <input
          type="search"
          aria-label="Search accounts"
          value={search}
          onChange={(e) => {
            setSearch(e.target.value);
            setPage(1);
          }}
          placeholder="Search accounts..."
          className="h-9 w-full rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] pr-3 pl-9 text-[13px]"
        />
      </div>

      <DataTable
        columns={columns}
        rows={items}
        rowKey={(r) => r.id}
        loading={loading}
        error={error}
        onRetry={() => void load()}
        emptyTitle="No accounts yet"
        emptyDescription="Add a customer account to group contacts and deals."
        footer={<Pagination page={page} pageSize={PAGE_SIZE} total={total} onPageChange={setPage} />}
      />

      <Dialog open={createOpen} onClose={() => setCreateOpen(false)} title="Create account">
        <form onSubmit={handleCreate} className="space-y-3">
          {formError && <ErrorPanel message={formError} />}
          <Input label="Company name" required value={name} onChange={(e) => setName(e.target.value)} />
          <Input label="Industry" value={industry} onChange={(e) => setIndustry(e.target.value)} placeholder="Manufacturing" />
          <Input label="Phone" value={phone} onChange={(e) => setPhone(e.target.value)} />
          <Input label="Website" value={website} onChange={(e) => setWebsite(e.target.value)} placeholder="https://example.in" />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setCreateOpen(false)}>Cancel</Button>
            <Button type="submit" loading={submitting}>Save account</Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
