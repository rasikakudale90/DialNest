import { describe, it, expect, vi, beforeEach } from "vitest";
import {
  clearSession,
  getAccessToken,
  getActiveOrganizationId,
  registerTenantCacheCleaner,
  setAccessToken,
  setActiveOrganizationId,
} from "@/lib/auth/session-store";
import { apiFetch, ApiError } from "@/lib/api/client";

describe("Phase C Session Store & API Client", () => {
  beforeEach(() => {
    clearSession();
    vi.restoreAllMocks();
  });

  it("clears registered tenant caches when switching organizations or signing out", () => {
    const cleaner = vi.fn();
    const unregister = registerTenantCacheCleaner(cleaner);

    setActiveOrganizationId("org-1");
    expect(getActiveOrganizationId()).toBe("org-1");
    expect(cleaner).toHaveBeenCalledTimes(1);

    setActiveOrganizationId("org-2");
    expect(getActiveOrganizationId()).toBe("org-2");
    expect(cleaner).toHaveBeenCalledTimes(2);

    clearSession();
    expect(getActiveOrganizationId()).toBeNull();
    expect(getAccessToken()).toBeNull();
    expect(cleaner).toHaveBeenCalledTimes(3);

    unregister();
  });

  it("injects Authorization and X-Organization-Id headers and parses ErrorEnvelope", async () => {
    setAccessToken("jwt-test-token");
    setActiveOrganizationId("org-abc");

    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          error: {
            code: "FORBIDDEN",
            message: "Permission denied.",
            request_id: "req-999",
            field_errors: [],
          },
        }),
        { status: 403, headers: { "Content-Type": "application/json" } },
      ),
    );

    await expect(apiFetch("/api/v1/crm/leads")).rejects.toMatchObject({
      name: "ApiError",
      status: 403,
      code: "FORBIDDEN",
      message: "Permission denied.",
      requestId: "req-999",
    } satisfies Partial<ApiError>);

    const [, init] = fetchMock.mock.calls[0]!;
    const headers = init?.headers as Headers;
    expect(headers.get("Authorization")).toBe("Bearer jwt-test-token");
    expect(headers.get("X-Organization-Id")).toBe("org-abc");
  });
});
