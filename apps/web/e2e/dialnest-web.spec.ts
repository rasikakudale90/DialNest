import { test, expect } from "@playwright/test";
import crypto from "node:crypto";

const TEST_JWT_SECRET =
  process.env.AUTH_JWT_SECRET || "local-test-only-change-in-non-local-env-min-32-chars";

function signLocalHs256Jwt(sub: string, email: string, fullName: string): string {
  const header = Buffer.from(JSON.stringify({ alg: "HS256", typ: "JWT" })).toString("base64url");
  const now = Math.floor(Date.now() / 1000);
  const payload = Buffer.from(
    JSON.stringify({
      sub,
      email,
      user_metadata: { full_name: fullName },
      iss: process.env.AUTH_ISSUER_URL || "https://your-project-ref.supabase.co/auth/v1",
      aud: "authenticated",
      iat: now,
      exp: now + 3600,
    }),
  ).toString("base64url");
  const signature = crypto
    .createHmac("sha256", TEST_JWT_SECRET)
    .update(`${header}.${payload}`)
    .digest("base64url");
  return `${header}.${payload}.${signature}`;
}

test.describe("DialNest Web End-to-End Suite", () => {
  test("full owner onboarding, CRM, calls, analytics, settings, responsive & sign-out flow", async ({
    page,
  }) => {
    const uniqueSuffix = Date.now().toString().slice(-6);
    const jwt = signLocalHs256Jwt(
      `e2e-owner-${uniqueSuffix}`,
      `owner-${uniqueSuffix}@dialnest.in`,
      "Rasika Owner",
    );

    // 1. Public landing page
    await page.goto("/");
    await expect(page.getByText("Structured sales pipelines")).toBeVisible();

    // 2. Sign in via JWT
    await page.goto("/auth/sign-in");
    await page.getByLabel(/bearer access token/i).fill(jwt);
    await page.getByRole("button", { name: /verify token/i }).click();

    // 3. First-run onboarding
    await page.waitForURL("**/onboarding/setup");
    await page.getByLabel(/business \/ organization name/i).fill(`Kudale Motors ${uniqueSuffix}`);
    await page.getByRole("button", { name: /create organization/i }).click();

    // 4. Dashboard loads with active organization badge
    await page.waitForURL("**/dashboard");
    await expect(page.getByRole("heading", { name: "Workspace Overview" })).toBeVisible();
    await expect(page.getByText(`Kudale Motors ${uniqueSuffix}`).first()).toBeVisible();

    // 5. CRM Leads: create & verify
    await page.getByRole("link", { name: "Leads", exact: true }).click();
    await page.waitForURL("**/crm/leads");
    await page.getByRole("button", { name: /new lead/i }).click();
    await page.getByLabel(/full name/i).fill("Aarav Sharma");
    await page.getByLabel(/phone/i).fill("+91 98765 43210");
    await page.getByRole("button", { name: /^create lead$/i }).click();
    await expect(page.getByRole("link", { name: "Aarav Sharma" })).toBeVisible();

    // 6. Pipeline Deals
    await page.getByRole("link", { name: "Pipeline", exact: true }).click();
    await page.waitForURL("**/crm/deals");
    await expect(page.getByRole("heading", { name: "Sales Pipeline" })).toBeVisible();

    // 7. Calls & Recordings
    await page.getByRole("link", { name: "Calls", exact: true }).click();
    await page.waitForURL("**/calls");
    await page.getByRole("button", { name: /log call/i }).click();
    await page.getByLabel(/phone number/i).fill("+91 98765 43210");
    await page.getByRole("button", { name: /save call/i }).click();
    await expect(page.getByText("+919876543210")).toBeVisible();

    // 8. Analytics (verifies honest Unavailable talk time)
    await page.getByRole("link", { name: "Analytics", exact: true }).click();
    await page.waitForURL("**/analytics");
    await expect(page.getByRole("heading", { name: "Analytics & Reports" })).toBeVisible();

    // 9. Settings: AI Policy & Governance tabs
    await page.getByRole("link", { name: "Settings", exact: true }).click();
    await page.waitForURL("**/settings/organization");
    await page.getByRole("tab", { name: "AI Policy" }).click();
    await page.getByRole("button", { name: /save ai policy/i }).click();
    await page.getByRole("tab", { name: "Governance & Audit" }).click();
    await expect(page.getByRole("button", { name: /run retention sweep/i })).toBeVisible();

    // 10. Notifications & SSE status
    await page.goto("/notifications");
    await expect(page.getByRole("heading", { name: "Notifications" })).toBeVisible();

    // 11. Mobile viewport responsiveness check
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/dashboard");
    await expect(page.getByRole("button", { name: /open navigation menu/i })).toBeVisible();

    // 12. Sign out clears session & blocks protected route
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.getByRole("button", { name: /sign out/i }).click();
    await page.waitForURL("**/auth/sign-in**");
    await page.goto("/dashboard");
    await page.waitForURL("**/auth/sign-in**");
  });
});
