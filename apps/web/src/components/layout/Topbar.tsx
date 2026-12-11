"use client";

import * as React from "react";
import Link from "next/link";
import { Bell, Building2, Copy, LogOut, Menu, Search, Smartphone } from "lucide-react";
import { useToast } from "@/components/feedback/Toast";

export interface TopbarProps {
  title?: string;
  organizationName?: string;
  deviceConnectCode?: string | null;
  userEmail?: string;
  userName?: string;
  unreadNotifications?: number;
  onOpenMobileMenu: () => void;
  onSwitchOrganization?: () => void;
  onSignOut?: () => void;
}

export function Topbar({
  organizationName,
  deviceConnectCode,
  userEmail,
  userName,
  unreadNotifications = 0,
  onOpenMobileMenu,
  onSwitchOrganization,
  onSignOut,
}: TopbarProps) {
  const { pushToast } = useToast();

  const copyConnectCode = () => {
    if (!deviceConnectCode || typeof navigator === "undefined") return;
    void navigator.clipboard?.writeText(deviceConnectCode);
    pushToast({
      tone: "info",
      title: "Device Connect Code copied",
      description: deviceConnectCode,
    });
  };

  return (
    <header className="sticky top-0 z-30 flex h-[var(--dn-header-height)] items-center justify-between gap-3 border-b border-[var(--dn-color-border-card)] bg-[var(--dn-color-app-bg)] px-4 lg:px-5">
      <div className="flex min-w-0 flex-1 items-center gap-3">
        <button
          type="button"
          onClick={onOpenMobileMenu}
          aria-label="Open navigation menu"
          className="inline-flex rounded-[var(--dn-radius-control)] p-1.5 text-[var(--dn-color-text-secondary)] hover:bg-white hover:text-[var(--dn-color-text-strong)] lg:hidden"
        >
          <Menu className="h-4 w-4" aria-hidden="true" />
        </button>

        {/* Compact white search bar matching dashboard.png */}
        <div className="relative hidden w-full max-w-[260px] sm:block">
          <Search
            className="pointer-events-none absolute top-2.5 left-3 h-3.5 w-3.5 text-[var(--dn-color-text-secondary)]"
            aria-hidden="true"
          />
          <input
            type="search"
            aria-label="Quick search"
            placeholder="Search leads, calls..."
            className="h-8 w-full rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-white pr-3 pl-8 text-[12.5px] text-[var(--dn-color-text-primary)] placeholder:text-[var(--dn-color-text-disabled)]"
          />
        </div>
      </div>

      <div className="flex items-center gap-2">
        {deviceConnectCode && (
          <button
            type="button"
            onClick={copyConnectCode}
            title="Android Device Connect Code (click to copy)"
            className="hidden items-center gap-1.5 rounded-[var(--dn-radius-pill)] border border-[var(--dn-color-border-card)] bg-white px-2.5 py-1 text-[11px] font-medium text-[var(--dn-color-text-secondary)] hover:border-[var(--dn-color-border-card-hover)] hover:text-[var(--dn-color-text-strong)] md:inline-flex"
          >
            <Smartphone className="h-3 w-3 text-[var(--dn-color-chart-teal)]" aria-hidden="true" />
            <span>Code:</span>
            <span className="dn-tabular font-semibold text-[var(--dn-color-text-strong)]">
              {deviceConnectCode}
            </span>
            <Copy className="h-3 w-3 opacity-70" aria-hidden="true" />
          </button>
        )}

        {organizationName && (
          <button
            type="button"
            onClick={onSwitchOrganization}
            title="Switch active organization"
            className="inline-flex items-center gap-1.5 rounded-[var(--dn-radius-pill)] border border-[var(--dn-color-border-card)] bg-white px-2.5 py-1 text-[11.5px] font-medium text-[var(--dn-color-text-strong)] hover:border-[var(--dn-color-border-card-hover)]"
          >
            <Building2 className="h-3.5 w-3.5 text-[var(--dn-color-sidebar)]" aria-hidden="true" />
            <span className="max-w-[140px] truncate">{organizationName}</span>
          </button>
        )}

        <Link
          href="/notifications"
          aria-label={`Notifications${unreadNotifications > 0 ? ` (${unreadNotifications} unread)` : ""}`}
          className="relative inline-flex h-8 w-8 items-center justify-center rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-white text-[var(--dn-color-text-secondary)] hover:border-[var(--dn-color-border-card-hover)] hover:text-[var(--dn-color-text-strong)]"
        >
          <Bell className="h-4 w-4" aria-hidden="true" />
          {unreadNotifications > 0 && (
            <span className="dn-tabular absolute -top-1 -right-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-[var(--dn-color-primary)] px-1 text-[9.5px] font-semibold text-white">
              {unreadNotifications > 9 ? "9+" : unreadNotifications}
            </span>
          )}
        </Link>

        {(userName || userEmail) && (
          <div className="hidden items-center gap-2 pl-1 sm:flex">
            <span className="flex h-7 w-7 items-center justify-center rounded-full bg-[var(--dn-color-deep-navy,var(--dn-palette-deep-navy))] text-[11px] font-semibold text-white">
              {(userName || userEmail || "U").slice(0, 2).toUpperCase()}
            </span>
            {onSignOut && (
              <button
                type="button"
                onClick={onSignOut}
                aria-label="Sign out"
                title="Sign out"
                className="inline-flex h-8 w-8 items-center justify-center rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-white text-[var(--dn-color-text-secondary)] hover:text-[var(--dn-color-danger)]"
              >
                <LogOut className="h-3.5 w-3.5" aria-hidden="true" />
              </button>
            )}
          </div>
        )}
      </div>
    </header>
  );
}
