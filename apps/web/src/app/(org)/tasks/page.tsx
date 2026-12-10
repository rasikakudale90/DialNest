"use client";

import * as React from "react";
import { CheckCircle2, Plus } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { Task } from "@/lib/api/crm-types";
import { PaginatedResponse } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { formatDateTime } from "@/lib/formatting/formatters";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { Pagination } from "@/components/ui/Pagination";
import { Tabs } from "@/components/ui/Tabs";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Dialog } from "@/components/ui/Dialog";
import { Input, Select } from "@/components/ui/Input";
import { PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

const PAGE_SIZE = 20;

export default function TasksPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canRead = hasPermission("crm:read");
  const canWrite = hasPermission("crm:write");

  const [statusFilter, setStatusFilter] = React.useState("all");
  const [items, setItems] = React.useState<Task[]>([]);
  const [total, setTotal] = React.useState(0);
  const [page, setPage] = React.useState(1);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [createOpen, setCreateOpen] = React.useState(false);
  const [title, setTitle] = React.useState("");
  const [priority, setPriority] = React.useState("medium");
  const [dueAt, setDueAt] = React.useState("");
  const [submitting, setSubmitting] = React.useState(false);

  const load = React.useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({
        limit: String(PAGE_SIZE),
        offset: String((page - 1) * PAGE_SIZE),
      });
      if (statusFilter !== "all") params.set("status", statusFilter);
      const res = await apiFetch<PaginatedResponse<Task>>(`/api/v1/crm/tasks?${params.toString()}`);
      setItems(res.items);
      setTotal(res.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load tasks.");
    } finally {
      setLoading(false);
    }
  }, [canRead, page, statusFilter]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await apiFetch("/api/v1/crm/tasks", {
        method: "POST",
        body: {
          title: title.trim(),
          priority,
          due_at: dueAt ? new Date(dueAt).toISOString() : undefined,
        },
      });
      pushToast({ tone: "success", title: "Task created" });
      setCreateOpen(false);
      setTitle("");
      setDueAt("");
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Could not create task",
        description: err instanceof Error ? err.message : "Error creating task.",
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleToggleComplete = async (task: Task) => {
    const nextStatus = task.status === "completed" ? "open" : "completed";
    try {
      await apiFetch(`/api/v1/crm/tasks/${task.id}`, {
        method: "PATCH",
        body: { status: nextStatus, version: task.version },
      });
      pushToast({ tone: "success", title: `Task marked ${nextStatus}` });
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Update failed",
        description: err instanceof Error ? err.message : "Unable to update task.",
      });
    }
  };

  if (!canRead) return <PermissionDenied />;

  const columns: DataTableColumn<Task>[] = [
    {
      key: "title",
      header: "Task",
      render: (r) => (
        <span className="font-medium text-[var(--dn-color-text-strong)]">{r.title}</span>
      ),
    },
    {
      key: "priority",
      header: "Priority",
      render: (r) => (
        <Badge tone={r.priority === "high" ? "warning" : "neutral"}>{r.priority}</Badge>
      ),
    },
    {
      key: "status",
      header: "Status",
      render: (r) => (
        <Badge tone={r.status === "completed" ? "success" : "info"}>{r.status}</Badge>
      ),
    },
    {
      key: "due",
      header: "Due",
      render: (r) => <span className="dn-tabular">{formatDateTime(r.due_at)}</span>,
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
            leftIcon={<CheckCircle2 className="h-3.5 w-3.5" />}
            onClick={() => void handleToggleComplete(r)}
          >
            {r.status === "completed" ? "Reopen" : "Complete"}
          </Button>
        ) : null,
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Tasks & Follow-ups"
        description="Track assigned follow-ups and AI-suggested tasks."
        actions={
          canWrite ? (
            <Button size="sm" leftIcon={<Plus className="h-3.5 w-3.5" />} onClick={() => setCreateOpen(true)}>
              New task
            </Button>
          ) : undefined
        }
      />

      <Tabs
        activeId={statusFilter}
        onChange={(id) => {
          setStatusFilter(id);
          setPage(1);
        }}
        items={[
          { id: "all", label: "All" },
          { id: "open", label: "Open" },
          { id: "in_progress", label: "In Progress" },
          { id: "completed", label: "Completed" },
        ]}
      />

      <DataTable
        columns={columns}
        rows={items}
        rowKey={(r) => r.id}
        loading={loading}
        error={error}
        onRetry={() => void load()}
        emptyTitle="No tasks match this filter"
        emptyDescription="Create a follow-up task or switch tabs."
        footer={<Pagination page={page} pageSize={PAGE_SIZE} total={total} onPageChange={setPage} />}
      />

      <Dialog open={createOpen} onClose={() => setCreateOpen(false)} title="Create follow-up task">
        <form onSubmit={handleCreate} className="space-y-3">
          <Input label="Task title" required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Send revised quote" />
          <Select label="Priority" value={priority} onChange={(e) => setPriority(e.target.value)}>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </Select>
          <Input label="Due date & time" type="datetime-local" value={dueAt} onChange={(e) => setDueAt(e.target.value)} />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setCreateOpen(false)}>Cancel</Button>
            <Button type="submit" loading={submitting}>Save task</Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
