"use client";

import * as React from "react";
import { Plus, Upload, UserPlus } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/AuthContext";
import { PageHeader } from "@/components/layout/PageHeader";
import { Tabs } from "@/components/ui/Tabs";
import { DataTable, DataTableColumn } from "@/components/data-display/DataTable";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Dialog } from "@/components/ui/Dialog";
import { Input, Select, Textarea } from "@/components/ui/Input";
import { PermissionDenied } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

interface MemberRow {
  id: string;
  user_id: string;
  email?: string;
  full_name?: string;
  status: string;
  team_id: string | null;
}

interface TeamRow {
  id: string;
  name: string;
  unit_type: string;
  parent_team_id: string | null;
}

interface RoleRow {
  id: string;
  name: string;
  slug: string;
  default_scope: string;
  is_system: boolean;
  permissions: string[];
}

interface InvitationRow {
  id: string;
  email: string;
  status: string;
  expires_at?: string;
}

export default function TeamAndRolesPage() {
  const { hasPermission } = useAuth();
  const { pushToast } = useToast();
  const canMemberRead = hasPermission("member:read");
  const canInvite = hasPermission("member:invite");
  const canTeamManage = hasPermission("hierarchy:manage");
  const canOnboarding = hasPermission("org:onboarding");

  const [tab, setTab] = React.useState<"members" | "teams" | "invitations" | "roles">("members");
  const [members, setMembers] = React.useState<MemberRow[]>([]);
  const [teams, setTeams] = React.useState<TeamRow[]>([]);
  const [invitations, setInvitations] = React.useState<InvitationRow[]>([]);
  const [roles, setRoles] = React.useState<RoleRow[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [inviteOpen, setInviteOpen] = React.useState(false);
  const [inviteEmail, setInviteEmail] = React.useState("");
  const [inviteRoleId, setInviteRoleId] = React.useState("");
  const [inviting, setInviting] = React.useState(false);

  const [teamOpen, setTeamOpen] = React.useState(false);
  const [teamName, setTeamName] = React.useState("");
  const [creatingTeam, setCreatingTeam] = React.useState(false);

  const [bulkOpen, setBulkOpen] = React.useState(false);
  const [bulkCsv, setBulkCsv] = React.useState("email,full_name,role_slug\n");
  const [bulking, setBulking] = React.useState(false);

  const load = React.useCallback(async () => {
    if (!canMemberRead) return;
    setLoading(true);
    setError(null);
    try {
      const [m, t, r, inv] = await Promise.all([
        apiFetch<MemberRow[]>("/api/v1/memberships"),
        apiFetch<TeamRow[]>("/api/v1/teams").catch(() => []),
        apiFetch<RoleRow[]>("/api/v1/roles").catch(() => []),
        apiFetch<InvitationRow[] | { items: InvitationRow[] }>("/api/v1/invitations").catch(() => []),
      ]);
      setMembers(m);
      setTeams(t);
      setRoles(r);
      setInvitations(Array.isArray(inv) ? inv : inv.items ?? []);
      if (r[0] && !inviteRoleId) setInviteRoleId(r[0].id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load team data.");
    } finally {
      setLoading(false);
    }
  }, [canMemberRead, inviteRoleId]);

  React.useEffect(() => {
    void load();
  }, [load]);

  const handleInvite = async (e: React.FormEvent) => {
    e.preventDefault();
    setInviting(true);
    try {
      await apiFetch("/api/v1/invitations", {
        method: "POST",
        body: { email: inviteEmail.trim(), role_id: inviteRoleId },
      });
      pushToast({ tone: "success", title: "Invitation created", description: inviteEmail.trim() });
      setInviteOpen(false);
      setInviteEmail("");
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Invitation failed",
        description: err instanceof Error ? err.message : "Could not send invitation.",
      });
    } finally {
      setInviting(false);
    }
  };

  const handleCreateTeam = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreatingTeam(true);
    try {
      await apiFetch("/api/v1/teams", {
        method: "POST",
        body: { name: teamName.trim(), unit_type: "team" },
      });
      pushToast({ tone: "success", title: "Team created" });
      setTeamOpen(false);
      setTeamName("");
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Failed",
        description: err instanceof Error ? err.message : "Could not create team.",
      });
    } finally {
      setCreatingTeam(false);
    }
  };

  const handleBulkOnboard = async (e: React.FormEvent) => {
    e.preventDefault();
    setBulking(true);
    try {
      await apiFetch("/api/v1/onboarding/employees/import-commit", {
        method: "POST",
        body: { csv_content: bulkCsv },
      });
      pushToast({ tone: "success", title: "Employees onboarded" });
      setBulkOpen(false);
      void load();
    } catch (err) {
      pushToast({
        tone: "error",
        title: "Import failed",
        description: err instanceof Error ? err.message : "Invalid CSV.",
      });
    } finally {
      setBulking(false);
    }
  };

  if (!canMemberRead) return <PermissionDenied />;

  const memberCols: DataTableColumn<MemberRow>[] = [
    {
      key: "member",
      header: "Member",
      render: (r) => (
        <div>
          <p className="font-medium text-[var(--dn-color-text-strong)]">
            {r.full_name || r.user_id.slice(0, 8)}
          </p>
          {r.email && <p className="text-[11px] text-[var(--dn-color-text-secondary)]">{r.email}</p>}
        </div>
      ),
    },
    {
      key: "status",
      header: "Status",
      render: (r) => <Badge tone={r.status === "active" ? "success" : "warning"}>{r.status}</Badge>,
    },
  ];

  const teamCols: DataTableColumn<TeamRow>[] = [
    { key: "name", header: "Team", render: (r) => <span className="font-medium">{r.name}</span> },
    { key: "type", header: "Unit Type", render: (r) => <Badge tone="neutral">{r.unit_type}</Badge> },
  ];

  const inviteCols: DataTableColumn<InvitationRow>[] = [
    { key: "email", header: "Email", render: (r) => r.email },
    {
      key: "status",
      header: "Status",
      render: (r) => <Badge tone={r.status === "pending" ? "info" : "neutral"}>{r.status}</Badge>,
    },
  ];

  const roleCols: DataTableColumn<RoleRow>[] = [
    { key: "name", header: "Role", render: (r) => <span className="font-medium">{r.name}</span> },
    { key: "scope", header: "Scope Ceiling", render: (r) => <Badge tone="info">{r.default_scope}</Badge> },
    {
      key: "perms",
      header: "Permissions",
      align: "right",
      render: (r) => <span className="dn-tabular">{r.permissions.length}</span>,
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Team, Hierarchy & Roles"
        description="Manage organization members, reporting teams, invitations, and RBAC scopes."
        actions={
          <div className="flex flex-wrap gap-2">
            {canOnboarding && (
              <Button size="sm" variant="secondary" leftIcon={<Upload className="h-3.5 w-3.5" />} onClick={() => setBulkOpen(true)}>
                Bulk CSV Onboard
              </Button>
            )}
            {canTeamManage && (
              <Button size="sm" variant="secondary" leftIcon={<Plus className="h-3.5 w-3.5" />} onClick={() => setTeamOpen(true)}>
                New team
              </Button>
            )}
            {canInvite && (
              <Button size="sm" leftIcon={<UserPlus className="h-3.5 w-3.5" />} onClick={() => setInviteOpen(true)}>
                Invite member
              </Button>
            )}
          </div>
        }
      />

      <Tabs
        activeId={tab}
        onChange={(id) => setTab(id as typeof tab)}
        items={[
          { id: "members", label: "Members", count: members.length },
          { id: "teams", label: "Teams", count: teams.length },
          { id: "invitations", label: "Invitations", count: invitations.length },
          { id: "roles", label: "Roles", count: roles.length },
        ]}
      />

      {tab === "members" && (
        <DataTable columns={memberCols} rows={members} rowKey={(r) => r.id} loading={loading} error={error} onRetry={() => void load()} />
      )}
      {tab === "teams" && (
        <DataTable columns={teamCols} rows={teams} rowKey={(r) => r.id} loading={loading} error={error} onRetry={() => void load()} />
      )}
      {tab === "invitations" && (
        <DataTable columns={inviteCols} rows={invitations} rowKey={(r) => r.id} loading={loading} error={error} onRetry={() => void load()} />
      )}
      {tab === "roles" && (
        <DataTable columns={roleCols} rows={roles} rowKey={(r) => r.id} loading={loading} error={error} onRetry={() => void load()} />
      )}

      <Dialog open={inviteOpen} onClose={() => setInviteOpen(false)} title="Invite team member">
        <form onSubmit={handleInvite} className="space-y-3">
          <Input label="Work Email" type="email" required value={inviteEmail} onChange={(e) => setInviteEmail(e.target.value)} />
          <Select label="Role" value={inviteRoleId} onChange={(e) => setInviteRoleId(e.target.value)}>
            {roles.map((r) => (
              <option key={r.id} value={r.id}>{r.name} ({r.default_scope})</option>
            ))}
          </Select>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setInviteOpen(false)}>Cancel</Button>
            <Button type="submit" loading={inviting}>Send invitation</Button>
          </div>
        </form>
      </Dialog>

      <Dialog open={teamOpen} onClose={() => setTeamOpen(false)} title="Create team">
        <form onSubmit={handleCreateTeam} className="space-y-3">
          <Input label="Team name" required value={teamName} onChange={(e) => setTeamName(e.target.value)} placeholder="West Zone Sales" />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setTeamOpen(false)}>Cancel</Button>
            <Button type="submit" loading={creatingTeam}>Create team</Button>
          </div>
        </form>
      </Dialog>

      <Dialog open={bulkOpen} onClose={() => setBulkOpen(false)} title="Bulk employee CSV onboarding">
        <form onSubmit={handleBulkOnboard} className="space-y-3">
          <Textarea label="CSV Content" rows={6} required value={bulkCsv} onChange={(e) => setBulkCsv(e.target.value)} hint="Columns: email, full_name, role_slug" />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setBulkOpen(false)}>Cancel</Button>
            <Button type="submit" loading={bulking}>Run onboarding import</Button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
