"use client";

import * as React from "react";
import Link from "next/link";
import { ArrowRightLeft, Plus, Search } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { Lead } from "@/lib/api/crm-types";
import { PaginatedResponse } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { Pagination } from "@/components/ui/Pagination";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Dialog } from "@/components/ui/Dialog";
import { Input } from "@/components/ui/Input";
import { ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

const PAGE_SIZE = 20;

export default function LeadsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canRead = hasPermission("crm:read");
  const canWrite = hasPermission("crm:write");

  const [items, setItems] = React.useState<Lead[]>([]);
  const [total, setTotal] = React.useState(0);
  const [page, setPage] = React.useState(1);
  const [search, setSearch] = React.useState("");
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [createOpen, setCreateOpen] = React.useState(false);
  const [fullName, setFullName] = React.useState("");
  const [phone, setPhone] = React.useState("");
  const [email, setEmail] = React.useState("");
  const [title, setTitle] = React.useState("");
  const [submitting, setSubmitting] = React.useState(false);
  const [formError, setFormError] = React.useState<string | null>(null);

  const [convertTarget, setConvertTarget] = React.useState<Lead | null>(null);
  const [dealTitle, setDealTitle] = React.useState("");
  const [dealAmountInr, setDealAmountInr] = React.useState("");
  const [converting, setConverting] = React.useState(false);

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
      const res = await apiFetch<PaginatedResponse<Lead>>(`/api/v1/crm/leads?${params.toString()}`);
      setItems(res.items);
      setTotal(res.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load leads.");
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
      await apiFetch<Lead>("/api/v1/crm/leads", {
        method: "POST",
        body: {
          full_name: fullName.trim(),
          phone: phone.trim() || undefined,
          email: email.trim() || undefined,
          title: title.trim() || fullName.trim(),
        },
      });
      pushToast({ tone: "success", title: "Lead created", description: fullName.trim() });
      setCreateOpen(false);
      setFullName("");
      setPhone("");
      setEmail("");
      setTitle("");
      void load();
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Could not create lead.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleConvert = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!convertTarget) return;
    setConverting(true);
    try {
      const amountNum = Number(dealAmountInr);
      await apiFetch(`/api/v1/crm/leads/${convertTarget.id}/convert`, {
        method: "POST",
        body: {
          create_deal: Boolean(dealTitle.trim()),
          deal_title: dealTitle.trim() || undefined,
          amount_minor: Number.isFinite(amountNum) && amountNum > 0 ? Math.round(amountNum * 100) : undefined,
          currency_code: "INR",
        },
      });
      pushToast({ tone: "success", title: "Lead converted", description: convertTarget.full_name });
      setConvertTarget(null);
      setDealTitle("");
      setDealAmountInr("");
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Conversion failed",
        description: err instanceof Error ? err.message : "Unable to convert lead.",
      });
    } finally {
      setConverting(false);
    }
  };

  if (!canRead) return <PermissionDenied />;

  const columns: DataTableColumn<Lead>[] = [
    {
      key: "name",
      header: "Lead",
      render: (r) => (
        <div>
          <Link
            href={`/crm/records/lead/${r.id}`}
            className="font-medium text-[var(--dn-color-text-strong)] hover:text-[var(--dn-color-primary)]"
          >
            {r.full_name}
          </Link>
          {r.title && <p className="text-[11px] text-[var(--dn-color-text-secondary)]">{r.title}</p>}
        </div>
      ),
    },
    {
      key: "phone",
      header: "Phone",
      render: (r) => (
        <span className="dn-tabular">{r.normalized_phone || r.phone || "—"}</span>
      ),
    },
    {
      key: "email",
      header: "Email",
      render: (r) => r.email || "—",
    },
    {
      key: "disposition",
      header: "Disposition",
      render: (r) => <Badge tone="neutral">{r.disposition || "New"}</Badge>,
    },
    {
      key: "actions",
      header: "Actions",
      align: "right",
      render: (r) =>
        canWrite ? (
          <Button
            size="sm"
            variant="secondary"
            leftIcon={<ArrowRightLeft className="h-3 w-3" />}
            onClick={() => {
              setConvertTarget(r);
              setDealTitle(`${r.full_name} Deal`);
            }}
          >
            Convert
          </Button>
        ) : null,
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Leads"
        description="Manage inbound and outbound leads with India-first phone normalization."
        actions={
          canWrite ? (
            <Button
              size="sm"
              leftIcon={<Plus className="h-3.5 w-3.5" />}
              onClick={() => setCreateOpen(true)}
            >
              New lead
            </Button>
          ) : undefined
        }
      />

      <div className="flex flex-wrap items-center gap-2">
        <div className="relative w-full max-w-xs">
          <Search
            className="pointer-events-none absolute top-2.5 left-3 h-4 w-4 text-[var(--dn-color-text-secondary)]"
            aria-hidden="true"
          />
          <input
            type="search"
            aria-label="Search leads"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
            placeholder="Search name, phone, or email..."
            className="h-9 w-full rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] pr-3 pl-9 text-[13px] text-[var(--dn-color-text-primary)] placeholder:text-[var(--dn-color-text-disabled)]"
          />
        </div>
      </div>

      <DataTable
        columns={columns}
        rows={items}
        rowKey={(r) => r.id}
        loading={loading}
        error={error}
        onRetry={() => void load()}
        emptyTitle="No leads found"
        emptyDescription="Create a lead to begin tracking qualification and calls."
        footer={
          <Pagination page={page} pageSize={PAGE_SIZE} total={total} onPageChange={setPage} />
        }
      />

      <Dialog open={createOpen} onClose={() => setCreateOpen(false)} title="Create lead">
        <form onSubmit={handleCreate} className="space-y-3">
          {formError && <ErrorPanel message={formError} />}
          <Input
            label="Full name"
            required
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            placeholder="Aarav Sharma"
          />
          <Input
            label="Phone"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            placeholder="+91 98765 43210"
          />
          <Input
            label="Email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="aarav@example.in"
          />
          <Input
            label="Title / Role"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Operations Head"
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setCreateOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={submitting}>
              Create lead
            </Button>
          </div>
        </form>
      </Dialog>

      <Dialog
        open={Boolean(convertTarget)}
        onClose={() => setConvertTarget(null)}
        title="Convert lead to contact & deal"
        description={convertTarget ? `Converting ${convertTarget.full_name}` : undefined}
      >
        <form onSubmit={handleConvert} className="space-y-3">
          <Input
            label="Deal title (leave blank to create contact only)"
            value={dealTitle}
            onChange={(e) => setDealTitle(e.target.value)}
          />
          <Input
            label="Deal value (INR)"
            type="number"
            min="0"
            step="1"
            value={dealAmountInr}
            onChange={(e) => setDealAmountInr(e.target.value)}
            placeholder="50000"
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setConvertTarget(null)}>
              Cancel
            </Button>
            <Button type="submit" loading={converting}>
              Confirm conversion
            </Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
