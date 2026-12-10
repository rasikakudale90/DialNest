import { test, expect } from "@playwright/test";

test.describe("DialNest Web End-to-End Suite", () => {
  test("full owner onboarding, CRM, Contact Timeline Drawer, Queue, Settings & sign-out flow", async ({
    page,
  }) => {
    const uniqueSuffix = Date.now().toString().slice(-6);

    // 1. Public landing page
    await page.goto("/");
    await expect(page.getByText("Turn every sales call")).toBeVisible();

    // 2. Sign up with Full Name, Work Email, Password & Confirm Password
    await page.goto("/auth/sign-in");
    await page.getByRole("tab", { name: "Sign Up" }).click();
    await page.getByLabel(/full name/i).fill("Rasika Kudale");
    await page.getByLabel(/work email/i).fill(`owner-${uniqueSuffix}@dialnest.in`);
    await page.getByLabel(/^password/i).fill("DialNest#2026");
    await page.getByLabel(/confirm password/i).fill("DialNest#2026");
    await page.getByRole("button", { name: /create account/i }).click();

    // 3. First-run onboarding with Organization Admin Password
    await page.waitForURL("**/onboarding/setup");
    await page.getByLabel(/business \/ organization name/i).fill(`Kudale Motors ${uniqueSuffix}`);
    await page.getByLabel(/workspace admin password/i).fill("OrgAdmin#2026");
    await page.getByLabel(/confirm password/i).fill("OrgAdmin#2026");
    await page.getByRole("button", { name: /create organization/i }).click();

    // 4. Dashboard loads with active organization & Device Connect Code pill
    await page.waitForURL("**/dashboard");
    await expect(page.getByRole("heading", { name: "CRM Dashboard" })).toBeVisible();
    await expect(page.getByText(`Kudale Motors ${uniqueSuffix}`).first()).toBeVisible();
    await expect(page.getByTitle(/android device connect code/i)).toBeVisible();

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

    // 7. Calls & Contact Timeline Slide-Over Drawer
    await page.getByRole("link", { name: "Calls", exact: true }).click();
    await page.waitForURL("**/calls");
    await page.getByRole("button", { name: /log call/i }).click();
    await page.getByLabel(/phone number/i).fill("+91 98765 43210");
    await page.getByRole("button", { name: /save call/i }).click();
    await expect(page.getByText("+919876543210")).toBeVisible();

    await page.getByRole("button", { name: /timeline/i }).first().click();
    await expect(page.getByRole("dialog")).toBeVisible();
    await expect(page.getByRole("link", { name: /open full report/i })).toBeVisible();
    await page.getByRole("button", { name: /close drawer/i }).click();

    // 8. Transcribe Queue
    await page.getByRole("link", { name: "Transcribe Queue", exact: true }).click();
    await page.waitForURL("**/calls/recordings/queue");
    await expect(page.getByRole("heading", { name: /transcribe & recording queue/i })).toBeVisible();

    // 9. Analytics
    await page.getByRole("link", { name: "Analytics", exact: true }).click();
    await page.waitForURL("**/analytics");
    await expect(page.getByRole("heading", { name: "Analytics & Reports" })).toBeVisible();

    // 10. Dedicated Settings Routes: Roles, AI Policy, Integrations, Governance
    await page.getByRole("link", { name: "Roles & RBAC", exact: true }).click();
    await page.waitForURL("**/settings/roles");
    await expect(page.getByRole("heading", { name: /roles & rbac matrix/i })).toBeVisible();

    await page.getByRole("link", { name: "AI Policy", exact: true }).click();
    await page.waitForURL("**/settings/ai-policy");
    await page.getByRole("button", { name: /save policy/i }).click();

    await page.getByRole("link", { name: "Integrations", exact: true }).click();
    await page.waitForURL("**/settings/integrations");
    await expect(page.getByRole("heading", { name: /integrations & webhooks/i })).toBeVisible();

    await page.getByRole("link", { name: "Governance", exact: true }).click();
    await page.waitForURL("**/settings/governance");
    await expect(page.getByRole("heading", { name: /data governance/i })).toBeVisible();

    // 11. Mobile viewport responsiveness check & static (non-sticky) hamburger
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/dashboard");
    const hamburger = page.getByRole("button", { name: /open navigation menu/i });
    await expect(hamburger).toBeVisible();
    const headerPos = await page.locator("header").evaluate((el) => getComputedStyle(el).position);
    expect(headerPos).not.toBe("sticky");
    expect(headerPos).not.toBe("fixed");

    // 12. Sign out clears session & blocks protected route
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.getByRole("button", { name: /sign out/i }).click();
    await page.waitForURL("**/auth/sign-in**");
    await page.goto("/dashboard");
    await page.waitForURL("**/auth/sign-in**");
  });
});
