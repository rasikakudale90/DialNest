"use client";

import * as React from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { CheckCircle2, MailCheck } from "lucide-react";
import { apiFetch } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/AuthContext";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { ErrorPanel } from "@/components/feedback/StatePanels";
import { useToast } from "@/components/feedback/Toast";

export default function AcceptInvitePage() {
  const params = useParams<{ token: string }>();
  const router = useRouter();
  const { user, loading, refreshSession, switchOrganization } = useAuth();
  const { pushToast } = useToast();

  const [accepting, setAccepting] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);
  const [acceptedOrgId, setAcceptedOrgId] = React.useState<string | null>(null);

  const token = decodeURIComponent(params.token ?? "");

  const handleAccept = async () => {
    setError(null);
    setAccepting(true);
    try {
      const result = await apiFetch<{ organization_id?: string }>("/api/v1/invitations/accept", {
        method: "POST",
        skipOrgHeader: true,
        body: { token },
      });
      await refreshSession(result.organization_id ?? null);
      if (result.organization_id) {
        await switchOrganization(result.organization_id);
        setAcceptedOrgId(result.organization_id);
      }
      pushToast({ tone: "success", title: "Invitation accepted" });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not accept invitation.");
    } finally {
      setAccepting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[var(--dn-color-app-bg)] p-4">
      <Card className="w-full max-w-md">
        <CardHeader>
          <div>
            <CardTitle>Accept organization invitation</CardTitle>
            <CardDescription>
              Join the invited DialNest workspace with your verified account.
            </CardDescription>
          </div>
          <MailCheck className="h-5 w-5 text-[var(--dn-color-sidebar)]" aria-hidden="true" />
        </CardHeader>

        {loading ? (
          <p className="text-[13px] text-[var(--dn-color-text-secondary)]">Checking session...</p>
        ) : !user ? (
          <div className="space-y-3">
            <p className="text-[13px] text-[var(--dn-color-text-primary)]">
              Please sign in first so your invitation can be bound to your verified identity.
            </p>
            <Link
              href={`/auth/sign-in?next=${encodeURIComponent(`/auth/invite/${token}`)}`}
              className="inline-flex h-9 w-full items-center justify-center rounded-[var(--dn-radius-control)] bg-[var(--dn-color-primary)] px-4 text-[13px] font-medium text-white hover:bg-[var(--dn-color-primary-hover)]"
            >
              Sign in to accept invitation
            </Link>
          </div>
        ) : acceptedOrgId ? (
          <div className="space-y-3">
            <div className="flex items-center gap-2 text-[13px] font-medium text-[var(--dn-color-success)]">
              <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
              Membership activated!
            </div>
            <Button className="w-full" onClick={() => router.replace("/dashboard")}>
              Go to workspace dashboard
            </Button>
          </div>
        ) : (
          <div className="space-y-3">
            {error && <ErrorPanel message={error} />}
            <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
              Signed in as <strong className="text-[var(--dn-color-text-strong)]">{user.email}</strong>.
            </p>
            <Button className="w-full" loading={accepting} onClick={handleAccept}>
              Accept invitation
            </Button>
          </div>
        )}
      </Card>
    </div>
  );
}
