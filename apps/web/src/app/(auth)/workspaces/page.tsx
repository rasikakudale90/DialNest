"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, Building2, LogOut, Plus, ShieldAlert } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { OrganizationDetail } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { webEnv } from "@/lib/config/env";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Dialog } from "@/components/ui/Dialog";
import { Input } from "@/components/ui/Input";
import { EmptyState, ErrorPanel } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

export default function WorkspacesPage() {
  const router = useRouter();
  const {
    user,
    organizations,
    activeOrganization,
    loading,
    error,
    switchOrganization,
    refreshSession,
    signOut,
  } = useAuth();
  const { pushToast } = useToast();

  const [createOpen, setCreateOpen] = React.useState(false);
  const [name, setName] = React.useState("");
  const [slug, setSlug] = React.useState("");
  const [adminPassword, setAdminPassword] = React.useState("");
  const [creating, setCreating] = React.useState(false);
  const [createError, setCreateError] = React.useState<string | null>(null);

  React.useEffect(() => {
    if (!loading && !user) {
      router.replace("/auth/sign-in?next=/workspaces");
    }
  }, [loading, user, router]);

  const handleSelect = async (orgId: string) => {
    await switchOrganization(orgId);
    router.replace("/dashboard");
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreateError(null);
    if (webEnv.requireOrgPassword && adminPassword.length < 8) {
      setCreateError("Organization admin password must be at least 8 characters.");
      return;
    }
    setCreating(true);
    try {
      const rawSlug = (slug.trim() || name.trim())
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "-")
        .replace(/^-+|-+$/g, "");
      const computedSlug = rawSlug.length >= 2 ? rawSlug : `org-${rawSlug || Date.now().toString(36)}`;
      const created = await apiFetch<OrganizationDetail>("/api/v1/organizations", {
        method: "POST",
        skipOrgHeader: true,
        body: {
          name: name.trim(),
          slug: computedSlug,
          locale: webEnv.defaultLocale,
          timezone: webEnv.defaultTimezone,
        },
      });
      await switchOrganization(created.id);
      pushToast({ tone: "success", title: "Organization created", description: created.name });
      setCreateOpen(false);
      router.replace("/dashboard");
    } catch (err) {
      setCreateError(err instanceof Error ? err.message : "Failed to create organization.");
    } finally {
      setCreating(false);
    }
  };

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[var(--dn-color-app-bg)] text-[13px] text-[var(--dn-color-text-secondary)]">
        Loading workspaces...
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[var(--dn-color-outer-surround)] px-4 py-8">
      <div className="mx-auto max-w-3xl space-y-5 rounded-[16px] border border-[rgb(133_134_175/35%)] bg-[var(--dn-color-app-bg)] p-6 shadow-[var(--dn-shadow-popover)]">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-[20px] font-semibold text-[var(--dn-color-text-strong)]">
              Select workspace
            </h1>
            <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
              Signed in as {user.full_name} ({user.email}). Switching clears tenant-scoped caches.
            </p>
          </div>
          <div className="flex items-center gap-2">
            {user.is_platform_super_admin && (
              <Link
                href="/admin/tenants"
                className="inline-flex h-8 items-center gap-1.5 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-3 text-[12px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)]"
              >
                <ShieldAlert className="h-3.5 w-3.5 text-[var(--dn-color-accent-warm)]" />
                Platform Admin
              </Link>
            )}
            <Button
              size="sm"
              leftIcon={<Plus className="h-3.5 w-3.5" />}
              onClick={() => setCreateOpen(true)}
            >
              New organization
            </Button>
            <Button
              size="sm"
              variant="secondary"
              leftIcon={<LogOut className="h-3.5 w-3.5" />}
              onClick={() => {
                signOut();
                router.replace("/auth/sign-in");
              }}
            >
              Sign out
            </Button>
          </div>
        </div>

        {error && <ErrorPanel message={error} onRetry={() => void refreshSession()} />}

        {organizations.length === 0 ? (
          <Card>
            <EmptyState
              title="No organization memberships yet"
              description="Create your first DialNest organization or accept an invitation link from your team admin."
              action={
                <Button onClick={() => setCreateOpen(true)} leftIcon={<Plus className="h-4 w-4" />}>
                  Create organization
                </Button>
              }
            />
          </Card>
        ) : (
          <div className="grid gap-3 sm:grid-cols-2">
            {organizations.map((org) => {
              const isActive = activeOrganization?.id === org.id;
              return (
                <Card key={org.id} interactive className="flex flex-col justify-between gap-3">
                  <CardHeader className="pb-0">
                    <div className="flex items-center gap-2.5">
                      <span className="flex h-8 w-8 items-center justify-center rounded-[7px] bg-[var(--dn-color-info-subtle)] text-[var(--dn-color-sidebar)]">
                        <Building2 className="h-4 w-4" aria-hidden="true" />
                      </span>
                      <div>
                        <CardTitle>{org.name}</CardTitle>
                        <CardDescription>/{org.slug}</CardDescription>
                      </div>
                    </div>
                    <Badge tone={org.lifecycle_state === "active" ? "success" : "warning"}>
                      {org.lifecycle_state}
                    </Badge>
                  </CardHeader>

                  <div className="flex items-center justify-between pt-2">
                    <span className="text-[11px] text-[var(--dn-color-text-secondary)]">
                      {isActive ? "Currently active" : "Click to enter"}
                    </span>
                    <Button
                      size="sm"
                      variant={isActive ? "secondary" : "primary"}
                      onClick={() => void handleSelect(org.id)}
                    >
                      {isActive ? "Resume" : "Open"}
                      <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                    </Button>
                  </div>
                </Card>
              );
            })}
          </div>
        )}
      </div>

      <Dialog
        open={createOpen}
        onClose={() => setCreateOpen(false)}
        title="Create organization"
        description="India-first defaults (en-IN, Asia/Kolkata) can be updated later in settings."
      >
        <form onSubmit={handleCreate} className="space-y-3.5">
          {createError && <ErrorPanel title="Could not create organization" message={createError} />}
          <Input
            label="Organization name"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Acme Sales India Pvt Ltd"
          />
          <Input
            label="URL slug (optional)"
            value={slug}
            onChange={(e) => setSlug(e.target.value)}
            placeholder="acme-sales-india"
          />
          {webEnv.requireOrgPassword && (
            <Input
              label="Workspace Admin Password"
              type="password"
              required
              minLength={8}
              value={adminPassword}
              onChange={(e) => setAdminPassword(e.target.value)}
              placeholder="Min 8 characters"
            />
          )}
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setCreateOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={creating}>
              Create &amp; open
            </Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
