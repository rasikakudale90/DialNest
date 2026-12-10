import Link from "next/link";
import {
  ArrowRight,
  Bot,
  CheckCircle2,
  GitBranch,
  Lock,
  PhoneCall,
  ShieldCheck,
  Smartphone,
} from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { InteractiveCard } from "@/components/motion/InteractiveCard";
import { StaggerGrid } from "@/components/motion/StaggerGrid";
import { LazyFloatingOrb } from "@/components/motion/LazyFloatingOrb";

export default function HomePage() {
  return (
    <div className="min-h-screen bg-[var(--dn-color-outer-surround)] p-0 sm:p-3">
      <div className="min-h-[calc(100vh-24px)] overflow-hidden bg-[var(--dn-color-app-bg)] text-[var(--dn-color-text-primary)] sm:rounded-[16px] sm:border sm:border-[rgb(133_134_175/35%)] sm:shadow-[var(--dn-shadow-popover)]">
        {/* Top Navigation */}
        <header className="sticky top-0 z-30 border-b border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)]">
          <div className="mx-auto flex h-[var(--dn-header-height)] max-w-6xl items-center justify-between px-4 sm:px-6">
            <Link href="/" className="flex items-center gap-2.5">
              <span className="dn-sidebar-surface flex h-7 w-7 items-center justify-center rounded-[7px] text-[12px] font-bold text-[#F5C563]">
                DN
              </span>
              <span className="text-[15px] font-semibold text-[var(--dn-color-text-strong)]">
                DialNest
              </span>
            </Link>

            <nav
              aria-label="Public navigation"
              className="hidden items-center gap-6 text-[13px] font-medium text-[var(--dn-color-text-secondary)] md:flex"
            >
              <a href="#features" className="hover:text-[var(--dn-color-text-strong)]">
                Features
              </a>
              <a href="#how-it-works" className="hover:text-[var(--dn-color-text-strong)]">
                How It Works
              </a>
              <a href="#android-privacy" className="hover:text-[var(--dn-color-text-strong)]">
                Android &amp; Consent
              </a>
            </nav>

            <div className="flex items-center gap-2">
              <Link
                href="/auth/sign-in"
                className="inline-flex h-8 items-center rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-3 text-[12.5px] font-medium text-[var(--dn-color-text-strong)] transition-colors hover:border-[var(--dn-color-border-card-hover)] hover:bg-[var(--dn-palette-canvas)]"
              >
                Sign in
              </Link>
              <Link
                href="/dashboard"
                className="dn-btn-teal inline-flex h-8 items-center gap-1.5 rounded-[var(--dn-radius-control)] px-3 text-[12.5px] font-medium"
              >
                Open workspace
                <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Link>
            </div>
          </div>
        </header>

        <main className="mx-auto max-w-6xl space-y-12 px-4 py-10 sm:px-6">
          {/* Hero */}
          <section className="grid items-center gap-6 lg:grid-cols-12">
            <div className="space-y-4 lg:col-span-7">
              <Badge tone="info" icon={<ShieldCheck className="h-3 w-3" />}>
                India-First Multi-Tenant CRM &amp; AI Call Intelligence
              </Badge>
              <h1 className="text-[28px] font-bold leading-tight tracking-tight text-[var(--dn-color-text-strong)] sm:text-[36px]">
                Turn every sales call and customer follow-up into structured pipeline intelligence.
              </h1>
              <p className="max-w-xl text-[14px] leading-relaxed text-[var(--dn-color-text-secondary)]">
                DialNest combines a full B2B CRM (leads, contacts, accounts, configurable pipelines,
                and tasks) with authorized call recording intake, evidence-linked AI transcripts, and
                strict PostgreSQL tenant isolation.
              </p>
              <div className="flex flex-wrap gap-2.5 pt-1">
                <Link
                  href="/auth/sign-in"
                  className="dn-btn-teal inline-flex h-9 items-center gap-2 rounded-[var(--dn-radius-control)] px-4 text-[13px] font-medium"
                >
                  Sign in to workspace
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
                <Link
                  href="/workspaces"
                  className="inline-flex h-9 items-center rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-4 text-[13px] font-medium text-[var(--dn-color-text-strong)] transition-all hover:-translate-y-[1px] hover:border-[var(--dn-color-border-card-hover)]"
                >
                  Select organization
                </Link>
              </div>
            </div>

            <Card className="space-y-3 lg:col-span-5">
              <LazyFloatingOrb className="h-[190px]" />
              <div className="flex items-center justify-between border-t border-[var(--dn-color-divider)] pt-3">
                <span className="text-[12px] font-semibold text-[var(--dn-color-text-strong)]">
                  Built for Indian B2B Sales Teams
                </span>
                <Badge tone="success">P0 Ready</Badge>
              </div>
              <ul className="space-y-2 text-[12.5px] text-[var(--dn-color-text-primary)]">
                <li className="flex items-start gap-2">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[var(--dn-color-success)]" />
                  <span>INR minor-unit deal tracking &amp; +91 E.164 normalization</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[var(--dn-color-success)]" />
                  <span>Contact Timeline drawer with inline audio &amp; AI evidence</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[var(--dn-color-success)]" />
                  <span>Protected human transcript corrections &amp; AI approval gates</span>
                </li>
              </ul>
            </Card>
          </section>

          {/* Core Capabilities with GSAP Stagger + Mouse-Hover Spotlight */}
          <section id="features" className="space-y-4">
            <div>
              <h2 className="text-[19px] font-semibold text-[var(--dn-color-text-strong)]">
                Core Platform Capabilities
              </h2>
              <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
                One shared backend and PostgreSQL database powering owner web management and field teams.
              </p>
            </div>
            <StaggerGrid className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <InteractiveCard>
                <div className="mb-2 flex items-center gap-2 text-[var(--dn-color-primary)]">
                  <GitBranch className="h-4 w-4" />
                  <span className="text-[13px] font-semibold text-[var(--dn-color-text-strong)]">
                    Universal CRM &amp; Pipeline
                  </span>
                </div>
                <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
                  Leads, contacts, accounts, duplicate merge, custom pipeline stages, and follow-up
                  tasks.
                </p>
              </InteractiveCard>
              <InteractiveCard>
                <div className="mb-2 flex items-center gap-2 text-[var(--dn-color-chart-teal)]">
                  <PhoneCall className="h-4 w-4" />
                  <span className="text-[13px] font-semibold text-[var(--dn-color-text-strong)]">
                    Call &amp; Recording Intake
                  </span>
                </div>
                <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
                  SIM call metadata sync, authorized manual/cloud audio upload, SHA-256 deduplication,
                  and retry queue.
                </p>
              </InteractiveCard>
              <InteractiveCard>
                <div className="mb-2 flex items-center gap-2 text-[var(--dn-color-sidebar)]">
                  <Bot className="h-4 w-4" />
                  <span className="text-[13px] font-semibold text-[var(--dn-color-text-strong)]">
                    Evidence-Linked AI
                  </span>
                </div>
                <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
                  Speaker-separated transcripts, timestamp evidence links, uncertainty badges, and
                  human review queues.
                </p>
              </InteractiveCard>
              <InteractiveCard>
                <div className="mb-2 flex items-center gap-2 text-[var(--dn-color-accent-warm)]">
                  <Lock className="h-4 w-4" />
                  <span className="text-[13px] font-semibold text-[var(--dn-color-text-strong)]">
                    RBAC &amp; Governance
                  </span>
                </div>
                <p className="text-[12.5px] text-[var(--dn-color-text-secondary)]">
                  Team hierarchy scoping, custom roles, retention policies, legal holds, and immutable
                  audit trails.
                </p>
              </InteractiveCard>
            </StaggerGrid>
          </section>

          {/* How It Works & Android Honesty */}
          <section id="how-it-works" className="grid gap-4 lg:grid-cols-2">
            <InteractiveCard id="android-privacy" className="space-y-2.5">
              <div className="flex items-center gap-2">
                <Smartphone className="h-4 w-4 text-[var(--dn-color-sidebar)]" />
                <h2 className="text-[15px] font-semibold text-[var(--dn-color-text-strong)]">
                  Honest Android Recording &amp; Consent Stance
                </h2>
              </div>
              <p className="mt-1.5 text-[12.5px] leading-relaxed text-[var(--dn-color-text-secondary)]">
                DialNest never claims universal SIM call recording or bypasses Android, OEM, or
                carrier restrictions. Employees pair using your organization&apos;s Device Connect
                Code for call metadata and authorized audio upload, with explicit consent and
                excluded-number privacy controls.
              </p>
            </InteractiveCard>

            <InteractiveCard className="space-y-2.5">
              <h2 className="text-[15px] font-semibold text-[var(--dn-color-text-strong)]">
                3-Step Workspace Onboarding
              </h2>
              <ol className="mt-1.5 list-decimal space-y-1.5 pl-4 text-[12.5px] text-[var(--dn-color-text-secondary)]">
                <li>Create your organization and configure IST timezone &amp; call dispositions.</li>
                <li>Invite managers and sales reps via email or bulk CSV onboarding.</li>
                <li>Track leads, deals, calls, and AI-assisted follow-ups in one workspace.</li>
              </ol>
            </InteractiveCard>
          </section>
        </main>

        <footer className="border-t border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] py-5">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 text-[12px] text-[var(--dn-color-text-secondary)] sm:px-6">
            <span>DialNest — Multi-Tenant CRM &amp; AI Call Intelligence</span>
            <div className="flex items-center gap-4">
              <Link href="/privacy" className="hover:text-[var(--dn-color-text-strong)]">
                Privacy Policy
              </Link>
              <Link href="/terms" className="hover:text-[var(--dn-color-text-strong)]">
                Terms of Service
              </Link>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
}
