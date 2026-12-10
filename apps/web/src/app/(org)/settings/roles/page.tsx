"use client";

import * as React from "react";
import { Plus } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/AuthContext";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Dialog } from "@/components/ui/Dialog";
import { Input, Select } from "@/components/ui/Input";
import { PermissionDenied, ErrorPanel } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

interface RoleItem {
  id: string;
  name: string;
  slug: string;
  default_scope: string;
  is_system: boolean;
  permissions: string[];
}

interface PermItem {
  permission: string;
  is_sensitive: boolean;
}

export default function RolesSettingsPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canRead = hasPermission("role:read");
  const canManage = hasPermission("role:manage");

  const [roles, setRoles] = React.useState<RoleItem[]>([]);
  const [catalogue, setCatalogue] = React.useState<PermItem[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [createOpen, setCreateOpen] = React.useState(false);
  const [name, setName] = React.useState("");
  const [slug, setSlug] = React.useState("");
  const [scope, setScope] = React.useState("team");
  const [selectedPerms, setSelectedPerms] = React.useState<Set<string>>(new Set(["org:read", "crm:read"]));
  const [saving, setSaving] = React.useState(false);

  const load = React.useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    setError(null);
    try {
      const [r, p] = await Promise.all([
        apiFetch<RoleItem[]>("/api/v1/roles"),
        apiFetch<PermItem[]>("/api/v1/roles/permissions"),
      ]);
      setRoles(r);
      setCatalogue(p);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load roles.");
    } finally {
      setLoading(false);
    }
  }, [canRead]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const togglePerm = (perm: string) => {
    setSelectedPerms((prev) => {
      const next = new Set(prev);
      if (next.has(perm)) next.delete(perm);
      else next.add(perm);
      return next;
    });
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const computedSlug =
        slug.trim().toLowerCase() ||
        name
          .trim()
          .toLowerCase()
          .replace(/[^a-z0-9]+/g, "_")
          .replace(/^_+|_+$/g, "");
      await apiFetch("/api/v1/roles", {
        method: "POST",
        body: {
          name: name.trim(),
          slug: computedSlug,
          default_scope: scope,
          permissions: Array.from(selectedPerms),
        },
      });
      pushToast({ tone: "success", title: "Custom role created" });
      setCreateOpen(false);
      setName("");
      setSlug("");
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Role creation failed",
        description: err instanceof Error ? err.message : "Could not create role.",
      });
    } finally {
      setSaving(false);
    }
  };

  if (!canRead) return <PermissionDenied />;

  return (
    <div className="space-y-4">
      <PageHeader
        title="Roles & RBAC Matrix"
        description="System and custom roles with explicit permission domains and scope ceilings."
        actions={
          canManage ? (
            <Button size="sm" leftIcon={<Plus className="h-3.5 w-3.5" />} onClick={() => setCreateOpen(true)}>
              New custom role
            </Button>
          ) : undefined
        }
      />

      {error && <ErrorPanel message={error} onRetry={() => void load()} />}

      <div className="grid gap-3 md:grid-cols-2">
        {!loading &&
          roles.map((r) => (
            <Card key={r.id}>
              <CardHeader>
                <div>
                  <CardTitle>{r.name}</CardTitle>
                  <CardDescription>
                    Slug: {r.slug} · {r.is_system ? "System Role" : "Custom Role"}
                  </CardDescription>
                </div>
                <Badge tone="info">{r.default_scope}</Badge>
              </CardHeader>
              <div className="flex flex-wrap gap-1.5">
                {r.permissions.map((perm) => (
                  <Badge key={perm} tone="neutral">
                    {perm}
                  </Badge>
                ))}
              </div>
            </Card>
          ))}
      </div>

      <Dialog open={createOpen} onClose={() => setCreateOpen(false)} title="Create custom role" maxWidthClass="max-w-2xl">
        <form onSubmit={handleCreate} className="space-y-3">
          <div className="grid gap-3 sm:grid-cols-2">
            <Input label="Role Name" required value={name} onChange={(e) => setName(e.target.value)} placeholder="Regional Lead" />
            <Select label="Scope Ceiling" value={scope} onChange={(e) => setScope(e.target.value)}>
              <option value="self">Self</option>
              <option value="assigned">Assigned</option>
              <option value="team">Team</option>
              <option value="hierarchy">Hierarchy</option>
              <option value="organization">Organization</option>
            </Select>
          </div>
          <div>
            <p className="mb-1.5 text-[12px] font-semibold text-[var(--dn-color-text-strong)]">
              Permissions Matrix ({selectedPerms.size} selected)
            </p>
            <div className="dn-native-scroll grid max-h-64 gap-1.5 overflow-y-auto rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-3 sm:grid-cols-2">
              {catalogue.map((item) => (
                <label key={item.permission} className="flex items-center gap-2 text-[12px]">
                  <input
                    type="checkbox"
                    checked={selectedPerms.has(item.permission)}
                    onChange={() => togglePerm(item.permission)}
                  />
                  <span>{item.permission}</span>
                  {item.is_sensitive && <Badge tone="warning">Sensitive</Badge>}
                </label>
              ))}
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setCreateOpen(false)}>Cancel</Button>
            <Button type="submit" loading={saving}>Create role</Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
