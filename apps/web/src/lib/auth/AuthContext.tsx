"use client";

import * as React from "react";
import { apiFetch, setUnauthorizedHandler } from "@/lib/api/client";
import { ActiveContext, AuthMeResponse, AuthUser, OrganizationSummary } from "@/lib/api/types";
import {
  clearSession,
  clearTenantCaches,
  getAccessToken,
  getActiveOrganizationId,
  setAccessToken,
  setActiveOrganizationId,
} from "./session-store";

interface AuthContextValue {
  user: AuthUser | null;
  organizations: OrganizationSummary[];
  activeOrganization: OrganizationSummary | null;
  activeContext: ActiveContext | null;
  permissions: ReadonlySet<string>;
  loading: boolean;
  error: string | null;
  refreshSession: (overrideOrgId?: string | null) => Promise<AuthMeResponse | null>;
  signInWithToken: (token: string) => Promise<AuthMeResponse | null>;
  switchOrganization: (organizationId: string) => Promise<void>;
  signOut: () => void;
  hasPermission: (permission: string) => boolean;
}

const AuthContext = React.createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = React.useState<AuthUser | null>(null);
  const [organizations, setOrganizations] = React.useState<OrganizationSummary[]>([]);
  const [activeContext, setActiveContext] = React.useState<ActiveContext | null>(null);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const resetState = React.useCallback(() => {
    setUser(null);
    setOrganizations([]);
    setActiveContext(null);
    setError(null);
  }, []);

  const refreshSession = React.useCallback(
    async (overrideOrgId?: string | null): Promise<AuthMeResponse | null> => {
      const token = getAccessToken();
      if (!token) {
        resetState();
        setLoading(false);
        return null;
      }

      setLoading(true);
      setError(null);
      try {
        let targetOrgId = overrideOrgId !== undefined ? overrideOrgId : getActiveOrganizationId();
        let me = await apiFetch<AuthMeResponse>("/api/v1/auth/me", {
          organizationId: targetOrgId,
          skipOrgHeader: !targetOrgId,
        });

        // Auto-select when user belongs to exactly one organization and none is active
        if (!me.active_context && me.organizations.length === 1 && me.organizations[0]) {
          targetOrgId = me.organizations[0].id;
          setActiveOrganizationId(targetOrgId);
          me = await apiFetch<AuthMeResponse>("/api/v1/auth/me", {
            organizationId: targetOrgId,
          });
        }

        setUser(me.user);
        setOrganizations(me.organizations);
        setActiveContext(me.active_context);
        return me;
      } catch (err) {
        const message = err instanceof Error ? err.message : "Failed to verify session.";
        setError(message);
        if (!getAccessToken()) {
          resetState();
        }
        return null;
      } finally {
        setLoading(false);
      }
    },
    [resetState],
  );

  React.useEffect(() => {
    setUnauthorizedHandler(() => {
      resetState();
    });
    void refreshSession();
    return () => setUnauthorizedHandler(null);
  }, [refreshSession, resetState]);

  const signInWithToken = React.useCallback(
    async (token: string) => {
      clearTenantCaches();
      setAccessToken(token);
      return refreshSession(null);
    },
    [refreshSession],
  );

  const switchOrganization = React.useCallback(
    async (organizationId: string) => {
      setActiveOrganizationId(organizationId);
      await refreshSession(organizationId);
    },
    [refreshSession],
  );

  const signOut = React.useCallback(() => {
    clearSession();
    resetState();
  }, [resetState]);

  const permissions = React.useMemo(
    () => new Set(activeContext?.effective_permissions ?? []),
    [activeContext],
  );

  const activeOrganization = React.useMemo(() => {
    if (!activeContext) return null;
    return organizations.find((o) => o.id === activeContext.organization_id) ?? null;
  }, [organizations, activeContext]);

  const hasPermission = React.useCallback(
    (permission: string) => permissions.has(permission),
    [permissions],
  );

  return (
    <AuthContext.Provider
      value={{
        user,
        organizations,
        activeOrganization,
        activeContext,
        permissions,
        loading,
        error,
        refreshSession,
        signInWithToken,
        switchOrganization,
        signOut,
        hasPermission,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = React.useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return ctx;
}
