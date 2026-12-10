"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import {
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  KeyRound,
  LogIn,
  ShieldCheck,
} from "lucide-react";
import { Button } from "@/components/ui/Button";
import { CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Input, Textarea } from "@/components/ui/Input";
import { Badge } from "@/components/ui/Badge";
import { LazyFloatingOrb } from "@/components/motion/LazyFloatingOrb";
import { useAuth } from "@/lib/auth/AuthContext";
import { useToast } from "@/components/feedback/Toast";

const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL;
const SUPABASE_ANON_KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

function SignInForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const nextPath = searchParams.get("next") || "/dashboard";
  const { signInWithToken, user } = useAuth();
  const { pushToast } = useToast();

  const [email, setEmail] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [fullName, setFullName] = React.useState("");
  const [bearerToken, setBearerToken] = React.useState("");
  const [showAdvancedToken, setShowAdvancedToken] = React.useState(false);
  const [submitting, setSubmitting] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  const supabaseConfigured = Boolean(SUPABASE_URL && SUPABASE_ANON_KEY);

  React.useEffect(() => {
    if (user) {
      router.replace(nextPath);
    }
  }, [user, router, nextPath]);

  const handleSupabaseLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!SUPABASE_URL || !SUPABASE_ANON_KEY) return;
    setError(null);
    setSubmitting(true);
    try {
      const res = await fetch(`${SUPABASE_URL}/auth/v1/token?grant_type=password`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          apikey: SUPABASE_ANON_KEY,
        },
        body: JSON.stringify({ email, password }),
      });
      const data = (await res.json()) as { access_token?: string; error_description?: string };
      if (!res.ok || !data.access_token) {
        throw new Error(data.error_description || "Invalid credentials.");
      }
      const me = await signInWithToken(data.access_token);
      if (!me) throw new Error("Unable to verify session with DialNest API.");
      pushToast({ tone: "success", title: "Signed in", description: `Welcome, ${me.user.full_name}` });
      router.replace(nextPath);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign-in failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleLocalEmailLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const res = await fetch("/api/dev-auth", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, fullName }),
      });
      const data = (await res.json()) as { access_token?: string; error?: { message?: string } };
      if (!res.ok || !data.access_token) {
        throw new Error(
          data.error?.message ||
            "Local dev sign-in is disabled. Configure Supabase Auth or use a Bearer JWT below.",
        );
      }
      const me = await signInWithToken(data.access_token);
      if (!me) throw new Error("Unable to verify session with DialNest API.");
      pushToast({ tone: "success", title: "Signed in", description: `Welcome, ${me.user.full_name}` });
      router.replace(nextPath);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign-in failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleTokenLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!bearerToken.trim()) {
      setError("Please enter a valid JWT access token.");
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      const me = await signInWithToken(bearerToken.trim());
      if (!me) {
        throw new Error("Token rejected by DialNest API (/api/v1/auth/me).");
      }
      pushToast({ tone: "success", title: "Session verified", description: me.user.email });
      router.replace(nextPath);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[var(--dn-color-outer-surround)] p-4 sm:p-6">
      <div className="grid w-full max-w-4xl overflow-hidden rounded-[18px] border border-[rgb(133_134_175/38%)] bg-[var(--dn-color-app-bg)] shadow-[var(--dn-shadow-popover)] md:grid-cols-12">
        {/* Left Brand Rail matching dashboard.png ocean-teal & warm-amber gradients */}
        <div className="dn-sidebar-surface flex flex-col justify-between p-6 text-white md:col-span-5">
          <div className="space-y-5">
            <Link href="/" className="inline-flex items-center gap-2.5">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-[rgb(255_255_255/18%)] text-[13px] font-bold text-[#F5C563]">
                DN
              </span>
              <span className="text-[18px] font-semibold tracking-tight">DialNest</span>
            </Link>

            <div className="space-y-2">
              <h1 className="text-[20px] font-semibold leading-snug">
                CRM &amp; AI Call Intelligence Workspace
              </h1>
              <p className="text-[12.5px] leading-relaxed text-white/80">
                Unified lead pipelines, Contact Timeline drawers, and human-verified call
                transcripts for your entire sales team.
              </p>
            </div>

            <ul className="space-y-2 text-[12px] text-white/90">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-[#F5C563]" />
                PostgreSQL RLS tenant isolation
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-[#F5C563]" />
                Evidence-linked AI insights &amp; approvals
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-[#F5C563]" />
                India-first INR &amp; +91 normalization
              </li>
            </ul>

            <LazyFloatingOrb className="h-[140px]" />
          </div>

          <div className="dn-sidebar-promo mt-6 rounded-[12px] p-3.5 text-white shadow-xs">
            <p className="text-[11px] font-semibold uppercase tracking-wider opacity-90">
              Multi-Tenant Workspace
            </p>
            <p className="mt-1 text-[12px] leading-snug">
              Role-scoped access for Owners, Admins, Managers, and Analysts.
            </p>
          </div>
        </div>

        {/* Right Auth Card Panel */}
        <div className="flex items-center justify-center bg-[var(--dn-color-app-bg)] p-6 sm:p-8 md:col-span-7">
          <div className="dn-card w-full p-6">
            <CardHeader className="px-0 pt-0">
              <div>
                <CardTitle>Sign in to your workspace</CardTitle>
                <CardDescription>
                  Authenticated access verified against your organization memberships.
                </CardDescription>
              </div>
              <Badge tone="info" icon={<ShieldCheck className="h-3 w-3" />}>
                {supabaseConfigured ? "SSO / Auth" : "Local Dev"}
              </Badge>
            </CardHeader>

            {error && (
              <div
                role="alert"
                className="mb-4 rounded-[var(--dn-radius-control)] border border-[rgb(198_83_83/35%)] bg-[var(--dn-color-danger-subtle)] px-3 py-2 text-[12px] text-[var(--dn-color-danger)]"
              >
                {error}
              </div>
            )}

            {supabaseConfigured ? (
              <form onSubmit={handleSupabaseLogin} className="space-y-3.5">
                <Input
                  label="Work Email"
                  type="email"
                  required
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="owner@company.in"
                />
                <Input
                  label="Password"
                  type="password"
                  required
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                <Button type="submit" loading={submitting} leftIcon={<LogIn className="h-4 w-4" />} className="w-full">
                  Sign in
                </Button>
              </form>
            ) : (
              <div className="space-y-4">
                <form onSubmit={handleLocalEmailLogin} className="space-y-3.5">
                  <Input
                    label="Work Email"
                    type="email"
                    required
                    autoComplete="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="rasika@dialnest.in"
                  />
                  <Input
                    label="Full Name"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder="Rasika Kudale"
                    hint="Local workspace session verified by DialNest API."
                  />
                  <Button
                    type="submit"
                    loading={submitting}
                    leftIcon={<LogIn className="h-4 w-4" />}
                    className="w-full"
                  >
                    Sign in to workspace
                  </Button>
                </form>

                <div className="border-t border-[var(--dn-color-divider)] pt-3">
                  <button
                    type="button"
                    onClick={() => setShowAdvancedToken((p) => !p)}
                    className="flex w-full items-center justify-between text-[12px] font-medium text-[var(--dn-color-text-secondary)] hover:text-[var(--dn-color-text-strong)]"
                  >
                    <span>Advanced: Sign in with Bearer JWT</span>
                    {showAdvancedToken ? (
                      <ChevronUp className="h-3.5 w-3.5" />
                    ) : (
                      <ChevronDown className="h-3.5 w-3.5" />
                    )}
                  </button>

                  {showAdvancedToken && (
                    <form onSubmit={handleTokenLogin} className="mt-3 space-y-2.5">
                      <Textarea
                        label="Bearer Access Token"
                        rows={3}
                        value={bearerToken}
                        onChange={(e) => setBearerToken(e.target.value)}
                        placeholder="Paste signed OIDC / HS256 JWT..."
                      />
                      <Button
                        type="submit"
                        size="sm"
                        variant="secondary"
                        loading={submitting}
                        leftIcon={<KeyRound className="h-3.5 w-3.5" />}
                        className="w-full"
                      >
                        Verify token &amp; sign in
                      </Button>
                    </form>
                  )}
                </div>
              </div>
            )}

            <div className="mt-4 border-t border-[var(--dn-color-divider)] pt-3 text-center text-[11.5px] text-[var(--dn-color-text-secondary)]">
              <Link href="/" className="hover:text-[var(--dn-color-primary)]">
                Back to DialNest home
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function SignInPage() {
  return (
    <React.Suspense
      fallback={
        <div className="flex min-h-screen items-center justify-center bg-[var(--dn-color-outer-surround)] text-[13px] text-[var(--dn-color-text-strong)]">
          Loading sign-in...
        </div>
      }
    >
      <SignInForm />
    </React.Suspense>
  );
}
