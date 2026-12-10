"use client";

import * as React from "react";
import Link from "next/link";
import { Download, Plus, Search, Upload } from "lucide-react";
import { apiDownload, apiFetch } from "@/lib/api/client";
import { Contact } from "@/lib/api/crm-types";
import { PaginatedResponse } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { Pagination } from "@/components/ui/Pagination";
import { Button } from "@/components/ui/Button";
import { Dialog } from "@/components/ui/Dialog";
import { Input, Textarea } from "@/components/ui/Input";
import { ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

const PAGE_SIZE = 20;

export default function ContactsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canRead = hasPermission("crm:read");
  const canWrite = hasPermission("crm:write");
  const canExport = hasPermission("crm:export");

  const [items, setItems] = React.useState<Contact[]>([]);
  const [total, setTotal] = React.useState(0);
  const [page, setPage] = React.useState(1);
  const [search, setSearch] = React.useState("");
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [createOpen, setCreateOpen] = React.useState(false);
  const [fullName, setFullName] = React.useState("");
  const [phone, setPhone] = React.useState("");
  const [email, setEmail] = React.useState("");
  const [submitting, setSubmitting] = React.useState(false);
  const [formError, setFormError] = React.useState<string | null>(null);

  const [importOpen, setImportOpen] = React.useState(false);
  const [csvText, setCsvText] = React.useState("full_name,phone,email\n");
  const [importing, setImporting] = React.useState(false);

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
      const res = await apiFetch<PaginatedResponse<Contact>>(
        `/api/v1/crm/contacts?${params.toString()}`,
      );
      setItems(res.items);
      setTotal(res.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load contacts.");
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
      await apiFetch<Contact>("/api/v1/crm/contacts", {
        method: "POST",
        body: {
          full_name: fullName.trim(),
          phone: phone.trim() || undefined,
          email: email.trim() || undefined,
        },
      });
      pushToast({ tone: "success", title: "Contact created" });
      setCreateOpen(false);
      setFullName("");
      setPhone("");
      setEmail("");
      void load();
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Could not create contact.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleImportCommit = async (e: React.FormEvent) => {
    e.preventDefault();
    setImporting(true);
    try {
      await apiFetch("/api/v1/crm/contacts/import-commit", {
        method: "POST",
        body: { csv_content: csvText },
      });
      pushToast({ tone: "success", title: "Contacts imported" });
      setImportOpen(false);
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Import failed",
        description: err instanceof Error ? err.message : "Invalid CSV format.",
      });
    } finally {
      setImporting(false);
    }
  };

  if (!canRead) return <PermissionDenied />;

  const columns: DataTableColumn<Contact>[] = [
    {
      key: "name",
      header: "Contact",
      render: (r) => (
        <Link
          href={`/crm/records/contact/${r.id}`}
          className="font-medium text-[var(--dn-color-text-strong)] hover:text-[var(--dn-color-primary)]"
        >
          {r.full_name}
        </Link>
      ),
    },
    {
      key: "phone",
      header: "Phone",
      render: (r) => <span className="dn-tabular">{r.normalized_phone || r.phone || "—"}</span>,
    },
    {
      key: "email",
      header: "Email",
      render: (r) => r.email || "—",
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Contacts"
        description="Customer contacts directory with deduplication and CSV import/export."
        actions={
          <div className="flex flex-wrap gap-2">
            {canExport && (
              <Button
                size="sm"
                variant="secondary"
                leftIcon={<Download className="h-3.5 w-3.5" />}
                onClick={() => void apiDownload("/api/v1/crm/export?entity_type=contacts", "dialnest-contacts.csv")}
              >
                Export CSV
              </Button>
            )}
            {canWrite && (
              <>
                <Button
                  size="sm"
                  variant="secondary"
                  leftIcon={<Upload className="h-3.5 w-3.5" />}
                  onClick={() => setImportOpen(true)}
                >
                  Import CSV
                </Button>
                <Button
                  size="sm"
                  leftIcon={<Plus className="h-3.5 w-3.5" />}
                  onClick={() => setCreateOpen(true)}
                >
                  New contact
                </Button>
              </>
            )}
          </div>
        }
      />

      <div className="relative w-full max-w-xs">
        <Search
          className="pointer-events-none absolute top-2.5 left-3 h-4 w-4 text-[var(--dn-color-text-secondary)]"
          aria-hidden="true"
        />
        <input
          type="search"
          aria-label="Search contacts"
          value={search}
          onChange={(e) => {
            setSearch(e.target.value);
            setPage(1);
          }}
          placeholder="Search contacts..."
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
        emptyTitle="No contacts yet"
        emptyDescription="Create a contact or import a CSV list."
        footer={<Pagination page={page} pageSize={PAGE_SIZE} total={total} onPageChange={setPage} />}
      />

      <Dialog open={createOpen} onClose={() => setCreateOpen(false)} title="Create contact">
        <form onSubmit={handleCreate} className="space-y-3">
          {formError && <ErrorPanel message={formError} />}
          <Input label="Full name" required value={fullName} onChange={(e) => setFullName(e.target.value)} />
          <Input label="Phone" value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="+91 98765 43210" />
          <Input label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setCreateOpen(false)}>Cancel</Button>
            <Button type="submit" loading={submitting}>Save contact</Button>
          </div>
        </form>
      </Dialog>

      <Dialog open={importOpen} onClose={() => setImportOpen(false)} title="Import contacts from CSV">
        <form onSubmit={handleImportCommit} className="space-y-3">
          <Textarea
            label="CSV Content"
            rows={6}
            required
            value={csvText}
            onChange={(e) => setCsvText(e.target.value)}
            hint="Columns: full_name, phone, email"
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setImportOpen(false)}>Cancel</Button>
            <Button type="submit" loading={importing}>Import contacts</Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
