"use client";

import * as React from "react";
import { LenisProvider } from "./LenisProvider";
import { MotionReveal } from "./MotionReveal";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";

export interface AppShellProps {
  title?: string;
  permissions?: ReadonlySet<string>;
  organizationName?: string;
  deviceConnectCode?: string | null;
  userEmail?: string;
  userName?: string;
  unreadNotifications?: number;
  onSwitchOrganization?: () => void;
  onSignOut?: () => void;
  children: React.ReactNode;
}

export function AppShell({
  title,
  permissions,
  organizationName,
  deviceConnectCode,
  userEmail,
  userName,
  unreadNotifications,
  onSwitchOrganization,
  onSignOut,
  children,
}: AppShellProps) {
  const [collapsed, setCollapsed] = React.useState(false);
  const [mobileOpen, setMobileOpen] = React.useState(false);

  return (
    <LenisProvider>
      <div className="min-h-screen bg-[var(--dn-color-outer-surround)] lg:p-3">
        <div className="flex min-h-[calc(100vh-24px)] overflow-hidden bg-[var(--dn-color-app-bg)] text-[var(--dn-color-text-primary)] lg:rounded-[16px] lg:border lg:border-[rgb(133_134_175/35%)] lg:shadow-[var(--dn-shadow-popover)]">
          <Sidebar
            permissions={permissions}
            collapsed={collapsed}
            onToggleCollapse={() => setCollapsed((prev) => !prev)}
            mobileOpen={mobileOpen}
            onCloseMobile={() => setMobileOpen(false)}
            deviceConnectCode={deviceConnectCode}
          />
          <div className="flex min-w-0 flex-1 flex-col">
            <Topbar
              title={title}
              organizationName={organizationName}
              deviceConnectCode={deviceConnectCode}
              userEmail={userEmail}
              userName={userName}
              unreadNotifications={unreadNotifications}
              onOpenMobileMenu={() => setMobileOpen(true)}
              onSwitchOrganization={onSwitchOrganization}
              onSignOut={onSignOut}
            />
            <main className="flex-1 p-[var(--dn-page-padding)]">
              <MotionReveal className="mx-auto max-w-[1440px]">{children}</MotionReveal>
            </main>
          </div>
        </div>
      </div>
    </LenisProvider>
  );
}
