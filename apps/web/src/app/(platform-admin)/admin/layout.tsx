"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Building2, LogOut, ShieldAlert, Activity, KeyRound } from "lucide-react";
import { useAuth } from "@/lib/auth/AuthContext";
import { PermissionDenied } from "@/components/feedback/StatePanels";
import { cn } from "@/lib/cn";

const ADMIN_LINKS = [
  { href: "/admin/tenants", label: "Tenants", icon: <Building2 className="h-4 w-4" /> },
  { href: "/admin/operations", label: "Operations", icon: <Activity className="h-4 w-4" /> },
  { href: "/admin/support-access", label: "Support Grants", icon: <KeyRound className="h-4 w-4" /> },
];

export default function PlatformAdminLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, loading, signOut } = useAuth();

  React.useEffect(() => {
    if (!loading && !user) {
      router.replace(`/auth/sign-in?next=${encodeURIComponent(pathname)}`);
    }
  }, [loading, user, router, pathname]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[var(--dn-color-app-bg)] text-[13px] text-[var(--dn-color-text-secondary)]">
        Verifying platform operator session...
      </div>
    );
  }

  if (!user.is_platform_super_admin) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[var(--dn-color-app-bg)] p-6">
        <PermissionDenied
          title="Platform Super Admin required"
          description="This area is strictly isolated from tenant workspaces and requires platform operator privileges."
        />
      </div>
    );
  }

  return (
    <div className="flex min-h-screen bg-[var(--dn-color-app-bg)]">
      <aside className="w-[228px] shrink-0 bg-[var(--dn-palette-deep-navy)] text-white">
        <div className="flex h-[var(--dn-header-height)] items-center gap-2 border-b border-white/15 px-4">
          <ShieldAlert className="h-4 w-4 text-[var(--dn-palette-copper)]" aria-hidden="true" />
          <span className="text-[14px] font-semibold">DialNest Platform</span>
        </div>
        <nav aria-label="Platform Admin navigation" className="p-2.5">
          <ul className="space-y-1">
            {ADMIN_LINKS.map((item) => {
              const active = pathname === item.href;
              return (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    className={cn(
                      "flex items-center gap-2.5 rounded-[var(--dn-radius-control)] px-2.5 py-2 text-[13px] font-medium",
                      active
                        ? "bg-white text-[var(--dn-color-text-strong)]"
                        : "text-white/85 hover:bg-white/10",
                    )}
                  >
                    {item.icon}
                    <span>{item.label}</span>
                  </Link>
                </li>
              );
            })}
          </ul>
        </nav>
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-[var(--dn-header-height)] items-center justify-between border-b border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] px-5">
          <span className="text-[13px] font-semibold text-[var(--dn-color-text-strong)]">
            Platform Super Admin Console
          </span>
          <div className="flex items-center gap-3">
            <Link
              href="/workspaces"
              className="text-[12px] font-medium text-[var(--dn-color-primary)] hover:underline"
            >
              Switch to tenant workspaces
            </Link>
            <button
              type="button"
              onClick={() => {
                signOut();
                router.replace("/auth/sign-in");
              }}
              aria-label="Sign out"
              className="rounded p-1.5 text-[var(--dn-color-text-secondary)] hover:text-[var(--dn-color-danger)]"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </header>
        <main className="flex-1 p-5">{children}</main>
      </div>
    </div>
  );
}
