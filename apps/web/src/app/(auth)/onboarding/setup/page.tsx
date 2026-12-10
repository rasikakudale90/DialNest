"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { Building2 } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { OrganizationDetail } from "@/lib/api/types";
import { useAuth } from "@/lib/auth/AuthContext";
import { webEnv } from "@/lib/config/env";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Input, Select } from "@/components/ui/Input";
import { ErrorPanel } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

export default function OnboardingSetupPage() {
  const router = useRouter();
  const { user, loading, switchOrganization } = useAuth();
  const { pushToast } = useToast();

  const [name, setName] = React.useState("");
  const [slug, setSlug] = React.useState("");
  const [adminPassword, setAdminPassword] = React.useState("");
  const [confirmPassword, setConfirmPassword] = React.useState("");
  const [timezone, setTimezone] = React.useState(webEnv.defaultTimezone);
  const [locale, setLocale] = React.useState(webEnv.defaultLocale);
  const [submitting, setSubmitting] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    if (!loading && !user) {
      router.replace("/auth/sign-in?next=/onboarding/setup");
    }
  }, [loading, user, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (webEnv.requireOrgPassword) {
      if (adminPassword.length < 8) {
        setError("Organization admin password must be at least 8 characters.");
        return;
      }
      if (adminPassword !== confirmPassword) {
        setError("Organization admin passwords do not match.");
        return;
      }
    }

    setSubmitting(true);
    try {
      const rawSlug = (slug.trim() || name.trim())
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "-")
        .replace(/^-+|-+$/g, "");
      const computedSlug = rawSlug.length >= 2 ? rawSlug : `org-${rawSlug || Date.now().toString(36)}`;
      const org = await apiFetch<OrganizationDetail>("/api/v1/organizations", {
        method: "POST",
        skipOrgHeader: true,
        body: {
          name: name.trim(),
          slug: computedSlug,
          timezone,
          locale,
        },
      });
      await switchOrganization(org.id);
      pushToast({ tone: "success", title: "Workspace ready", description: org.name });
      router.replace("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not initialize organization.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[var(--dn-color-outer-surround)] p-4">
      <Card className="w-full max-w-lg shadow-[var(--dn-shadow-popover)]">
        <CardHeader>
          <div>
            <CardTitle>Set up your {webEnv.appName} organization</CardTitle>
            <CardDescription>
              Create your tenant workspace to start managing leads, pipelines, and call intelligence.
            </CardDescription>
          </div>
          <Building2 className="h-5 w-5 text-[var(--dn-color-sidebar)]" aria-hidden="true" />
        </CardHeader>

        <form onSubmit={handleSubmit} className="space-y-3.5">
          {error && <ErrorPanel title="Could not create organization" message={error} />}
          <Input
            label="Business / Organization Name"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Kudale Motors Pvt Ltd"
          />
          <Input
            label="Workspace Slug (optional)"
            value={slug}
            onChange={(e) => setSlug(e.target.value)}
            placeholder="kudale-motors"
          />
          {webEnv.requireOrgPassword && (
            <div className="grid gap-3 sm:grid-cols-2">
              <Input
                label="Workspace Admin Password"
                type="password"
                required
                minLength={8}
                autoComplete="new-password"
                value={adminPassword}
                onChange={(e) => setAdminPassword(e.target.value)}
                placeholder="Min 8 characters"
              />
              <Input
                label="Confirm Password"
                type="password"
                required
                minLength={8}
                autoComplete="new-password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="Re-enter password"
              />
            </div>
          )}
          <div className="grid gap-3 sm:grid-cols-2">
            <Select
              label="Timezone"
              value={timezone}
              onChange={(e) => setTimezone(e.target.value)}
            >
              <option value="Asia/Kolkata">Asia/Kolkata (IST)</option>
              <option value="UTC">UTC</option>
            </Select>
            <Select
              label="Locale"
              value={locale}
              onChange={(e) => setLocale(e.target.value)}
            >
              <option value="en-IN">English (India)</option>
              <option value="en-US">English (US)</option>
            </Select>
          </div>
          <Button type="submit" loading={submitting} className="w-full">
            Create organization &amp; continue
          </Button>
        </form>
      </Card>
    </div>
  );
}
