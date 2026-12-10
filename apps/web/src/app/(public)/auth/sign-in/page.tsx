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
  UserPlus,
} from "lucide-react";
import { Button } from "@/components/ui/Button";
import { CardDescription, CardHeader, CardTitle } from "@/components/ui/Card";
import { Input, Textarea } from "@/components/ui/Input";
import { Badge } from "@/components/ui/Badge";
import { Tabs } from "@/components/ui/Tabs";
import { useAuth } from "@/lib/auth/AuthContext";
import { webEnv } from "@/lib/config/env";
import { useToast } from "@/components/feedback/Toast";

function SignInForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const nextPath = searchParams.get("next") || "/dashboard";
  const { signInWithToken, user } = useAuth();
  const { pushToast } = useToast();

  const [mode, setMode] = React.useState<"signin" | "signup">("signin");
  const [email, setEmail] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [confirmPassword, setConfirmPassword] = React.useState("");
  const [fullName, setFullName] = React.useState("");
  const [bearerToken, setBearerToken] = React.useState("");
  const [showAdvancedToken, setShowAdvancedToken] = React.useState(false);
  const [submitting, setSubmitting] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  const supabaseConfigured =
    webEnv.authMode === "supabase" && Boolean(webEnv.supabaseUrl && webEnv.supabaseAnonKey);

  React.useEffect(() => {
    if (user) {
      router.replace(nextPath);
    }
  }, [user, router, nextPath]);

  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }
    if (mode === "signup" && password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setSubmitting(true);
    try {
      let accessToken: string | undefined;

      if (supabaseConfigured) {
        const endpoint =
          mode === "signup"
            ? `${webEnv.supabaseUrl}/auth/v1/signup`
            : `${webEnv.supabaseUrl}/auth/v1/token?grant_type=password`;
        const payload =
          mode === "signup"
            ? { email, password, data: { full_name: fullName.trim() } }
            : { email, password };

        const res = await fetch(endpoint, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            apikey: webEnv.supabaseAnonKey,
          },
          body: JSON.stringify(payload),
        });
        const data = (await res.json()) as {
          access_token?: string;
          error_description?: string;
          msg?: string;
        };
        if (!res.ok || !data.access_token) {
          throw new Error(data.error_description || data.msg || "Authentication failed.");
        }
        accessToken = data.access_token;
      } else {
        const res = await fetch("/api/dev-auth", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            mode,
            email,
            password,
            fullName: fullName.trim() || undefined,
          }),
        });
        const data = (await res.json()) as { access_token?: string; error?: { message?: string } };
        if (!res.ok || !data.access_token) {
          throw new Error(
            data.error?.message ||
              "Local dev auth is disabled. Set LOCAL_DEV_AUTH=true or configure Supabase Auth.",
          );
        }
        accessToken = data.access_token;
      }

      const me = await signInWithToken(accessToken);
      if (!me) throw new Error("Unable to verify session with DialNest API.");
      pushToast({
        tone: "success",
        title: mode === "signup" ? "Account created" : "Signed in",
        description: `Welcome, ${me.user.full_name}`,
      });
      router.replace(nextPath);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed.");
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
              <span className="text-[18px] font-semibold tracking-tight">{webEnv.appName}</span>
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
                <CardTitle>{mode === "signup" ? "Create your account" : "Sign in to workspace"}</CardTitle>
                <CardDescription>
                  {mode === "signup"
                    ? "Register with your work email and password to set up your organization."
                    : "Enter your work email and password."}
                </CardDescription>
              </div>
              <Badge tone="info" icon={<ShieldCheck className="h-3 w-3" />}>
                {supabaseConfigured ? "Supabase" : "Local Auth"}
              </Badge>
            </CardHeader>

            <div className="mb-4">
              <Tabs
                activeId={mode}
                onChange={(id) => {
                  setMode(id as "signin" | "signup");
                  setError(null);
                }}
                items={[
                  { id: "signin", label: "Sign In" },
                  { id: "signup", label: "Sign Up" },
                ]}
              />
            </div>

            {error && (
              <div
                role="alert"
                className="mb-4 rounded-[var(--dn-radius-control)] border border-[rgb(198_83_83/35%)] bg-[var(--dn-color-danger-subtle)] px-3 py-2 text-[12px] text-[var(--dn-color-danger)]"
              >
                {error}
              </div>
            )}

            <form onSubmit={handleAuthSubmit} className="space-y-3">
              {mode === "signup" && (
                <Input
                  label="Full Name"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Rasika Kudale"
                />
              )}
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
                label="Password"
                type="password"
                required
                minLength={8}
                autoComplete={mode === "signup" ? "new-password" : "current-password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Minimum 8 characters"
              />
              {mode === "signup" && (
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
              )}
              <Button
                type="submit"
                loading={submitting}
                leftIcon={mode === "signup" ? <UserPlus className="h-4 w-4" /> : <LogIn className="h-4 w-4" />}
                className="w-full"
              >
                {mode === "signup" ? "Create account & continue" : "Sign in to workspace"}
              </Button>
            </form>

            <div className="mt-4 border-t border-[var(--dn-color-divider)] pt-3">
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

            <div className="mt-4 border-t border-[var(--dn-color-divider)] pt-3 text-center text-[11.5px] text-[var(--dn-color-text-secondary)]">
              <Link href="/" className="hover:text-[var(--dn-color-primary)]">
                Back to {webEnv.appName} home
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
