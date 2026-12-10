const TOKEN_KEY = "dialnest.access_token";
const ORG_KEY = "dialnest.active_org_id";
const SUPPORT_GRANT_KEY = "dialnest.support_grant_id";

type CacheCleaner = () => void;
const tenantCacheCleaners = new Set<CacheCleaner>();

export function registerTenantCacheCleaner(cleaner: CacheCleaner): () => void {
  tenantCacheCleaners.add(cleaner);
  return () => {
    tenantCacheCleaners.delete(cleaner);
  };
}

export function clearTenantCaches(): void {
  for (const cleaner of tenantCacheCleaners) {
    try {
      cleaner();
    } catch {
      // Ignore cleanup errors during tenant switch/logout
    }
  }
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.sessionStorage.getItem(TOKEN_KEY);
}

export function setAccessToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    window.sessionStorage.setItem(TOKEN_KEY, token.trim());
  } else {
    window.sessionStorage.removeItem(TOKEN_KEY);
  }
}

export function getActiveOrganizationId(): string | null {
  if (typeof window === "undefined") return null;
  return window.sessionStorage.getItem(ORG_KEY);
}

export function setActiveOrganizationId(orgId: string | null): void {
  if (typeof window === "undefined") return;
  const current = window.sessionStorage.getItem(ORG_KEY);
  if (current !== orgId) {
    clearTenantCaches();
  }
  if (orgId) {
    window.sessionStorage.setItem(ORG_KEY, orgId);
  } else {
    window.sessionStorage.removeItem(ORG_KEY);
  }
}

export function getSupportGrantId(): string | null {
  if (typeof window === "undefined") return null;
  return window.sessionStorage.getItem(SUPPORT_GRANT_KEY);
}

export function setSupportGrantId(grantId: string | null): void {
  if (typeof window === "undefined") return;
  if (grantId) {
    window.sessionStorage.setItem(SUPPORT_GRANT_KEY, grantId);
  } else {
    window.sessionStorage.removeItem(SUPPORT_GRANT_KEY);
  }
}

export function clearSession(): void {
  clearTenantCaches();
  if (typeof window === "undefined") return;
  window.sessionStorage.removeItem(TOKEN_KEY);
  window.sessionStorage.removeItem(ORG_KEY);
  window.sessionStorage.removeItem(SUPPORT_GRANT_KEY);
}
