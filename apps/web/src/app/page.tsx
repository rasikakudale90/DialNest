import Link from "next/link";
import { ArrowRight, CheckCircle2, Lock, PhoneCall, ShieldCheck } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";

export default function HomePage() {
  return (
    <div className="min-h-screen bg-[var(--dn-color-app-bg)] text-[var(--dn-color-text-primary)]">
      {/* Compact top bar */}
      <header className="border-b border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)]">
        <div className="mx-auto flex h-[var(--dn-header-height)] max-w-6xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-2.5">
            <span className="flex h-7 w-7 items-center justify-center rounded-[7px] bg-[var(--dn-color-sidebar)] text-[12px] font-bold text-white">
              DN
            </span>
            <span className="text-[15px] font-semibold text-[var(--dn-color-text-strong)]">
              DialNest
            </span>
          </div>
          <div className="flex items-center gap-2.5">
            <Link
              href="/auth/sign-in"
              className="inline-flex h-8 items-center rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-3 text-[12.5px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)] hover:bg-[var(--dn-palette-canvas)]"
            >
              Sign in
            </Link>
            <Link
              href="/dashboard"
              className="inline-flex h-8 items-center gap-1.5 rounded-[var(--dn-radius-control)] bg-[var(--dn-color-primary)] px-3 text-[12.5px] font-medium text-white hover:bg-[var(--dn-color-primary-hover)]"
            >
              Open workspace
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
        <div className="mb-8 max-w-2xl">
          <Badge tone="info" icon={<ShieldCheck className="h-3 w-3" />}>
            Multi-tenant CRM &amp; AI Call Intelligence
          </Badge>
          <h1 className="mt-3 text-[26px] font-semibold leading-tight tracking-tight text-[var(--dn-color-text-strong)]">
            Structured sales pipelines and evidence-linked call intelligence.
          </h1>
          <p className="mt-2 text-[14px] text-[var(--dn-color-text-secondary)]">
            Built for Indian B2B sales teams with strict tenant isolation, role-scoped analytics,
            and human-verified AI call review.
          </p>
          <div className="mt-5 flex flex-wrap gap-2.5">
            <Link
              href="/auth/sign-in"
              className="inline-flex h-9 items-center gap-2 rounded-[var(--dn-radius-control)] bg-[var(--dn-color-primary)] px-4 text-[13px] font-medium text-white hover:bg-[var(--dn-color-primary-hover)]"
            >
              Sign in to workspace
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Link>
            <Link
              href="/workspaces"
              className="inline-flex h-9 items-center rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-4 text-[13px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)]"
            >
              Select organization
            </Link>
          </div>
        </div>

        <div className="grid gap-3 md:grid-cols-3">
          <Card>
            <div className="mb-2 flex items-center gap-2 text-[var(--dn-color-sidebar)]">
              <Lock className="h-4 w-4" aria-hidden="true" />
              <span className="text-[12px] font-semibold text-[var(--dn-color-text-strong)]">
                Tenant-Isolated CRM
              </span>
            </div>
            <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
              Leads, contacts, accounts, deals, and tasks scoped by PostgreSQL RLS and role-based
              hierarchy permissions.
            </p>
          </Card>

          <Card>
            <div className="mb-2 flex items-center gap-2 text-[var(--dn-color-chart-teal)]">
              <PhoneCall className="h-4 w-4" aria-hidden="true" />
              <span className="text-[12px] font-semibold text-[var(--dn-color-text-strong)]">
                Honest Recording Intake
              </span>
            </div>
            <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
              Authorized recording uploads, SHA-256 deduplication, and transparent processing
              lifecycle states without bypassing OS restrictions.
            </p>
          </Card>

          <Card>
            <div className="mb-2 flex items-center gap-2 text-[var(--dn-color-primary)]">
              <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
              <span className="text-[12px] font-semibold text-[var(--dn-color-text-strong)]">
                Human-Verified AI Insights
              </span>
            </div>
            <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
              Transcript segments linked to evidence timestamps, with approval queues and protected
              human corrections.
            </p>
          </Card>
        </div>
      </main>
    </div>
  );
}
