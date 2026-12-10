"use client";

import * as React from "react";
import { usePathname, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/AppShell";
import { Skeleton } from "@/components/feedback/Skeleton";
import { ErrorPanel, PermissionDenied } from "@/components/feedback/StatePanels";
import { Card } from "@/components/ui/Card";
import { apiFetch } from "@/lib/api/client";
import { OrganizationDetail } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";

export interface WorkspaceGuardProps {
  title?: string;
  requiredPermission?: string;
  children: React.ReactNode;
}

export function WorkspaceGuard({
  title,
  requiredPermission,
  children,
}: WorkspaceGuardProps) {
  const router = useRouter();
  const pathname = usePathname();
  const {
    user,
    organizations,
    activeOrganization,
    activeContext,
    permissions,
    loading,
    error,
    refreshSession,
    signOut,
    hasPermission,
  } = useAuth();

  const [deviceConnectCode, setDeviceConnectCode] = React.useState<string | null>(null);

  React.useEffect(() => {
    if (!activeContext || !hasPermission("org:read")) {
      setDeviceConnectCode(null);
      return;
    }
    apiFetch<OrganizationDetail>("/api/v1/organizations/current")
      .then((org) => setDeviceConnectCode(org.device_connect_code ?? null))
      .catch(() => setDeviceConnectCode(null));
  }, [activeContext, hasPermission]);

  React.useEffect(() => {
    if (loading) return;
    if (!user) {
      router.replace(`/auth/sign-in?next=${encodeURIComponent(pathname)}`);
      return;
    }
    if (organizations.length === 0) {
      router.replace("/onboarding/setup");
      return;
    }
    if (!activeContext) {
      router.replace("/workspaces");
    }
  }, [loading, user, organizations.length, activeContext, router, pathname]);

  if (loading || !user || !activeContext) {
    return (
      <div className="min-h-screen bg-[var(--dn-color-app-bg)] p-6">
        <div className="mx-auto max-w-5xl space-y-4">
          <Skeleton className="h-10 w-64" />
          <div className="grid gap-3 sm:grid-cols-3">
            <Card>
              <Skeleton className="h-20 w-full" />
            </Card>
            <Card>
              <Skeleton className="h-20 w-full" />
            </Card>
            <Card>
              <Skeleton className="h-20 w-full" />
            </Card>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-[var(--dn-color-app-bg)] p-6">
        <div className="mx-auto max-w-2xl">
          <ErrorPanel message={error} onRetry={() => void refreshSession()} />
        </div>
      </div>
    );
  }

  return (
    <AppShell
      title={title}
      permissions={permissions}
      organizationName={activeOrganization?.name}
      deviceConnectCode={deviceConnectCode}
      userName={user.full_name}
      userEmail={user.email}
      onSwitchOrganization={() => router.push("/workspaces")}
      onSignOut={() => {
        signOut();
        router.replace("/auth/sign-in");
      }}
    >
      {requiredPermission && !hasPermission(requiredPermission) ? (
        <PermissionDenied />
      ) : (
        children
      )}
    </AppShell>
  );
}
