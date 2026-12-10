"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  Bot,
  Building2,
  CheckSquare,
  ChevronLeft,
  ChevronRight,
  FileAudio2,
  GitBranch,
  KeyRound,
  LayoutDashboard,
  PhoneCall,
  Plug,
  Settings,
  ShieldAlert,
  ShieldCheck,
  Target,
  Users,
  X,
} from "lucide-react";
import { cn } from "@/lib/cn";

export interface NavItem {
  label: string;
  href: string;
  icon: React.ReactNode;
  requiredPermission?: string;
}

export interface NavGroup {
  title: string;
  items: NavItem[];
}

export const WORKSPACE_NAV_GROUPS: NavGroup[] = [
  {
    title: "Overview",
    items: [
      {
        label: "Dashboard",
        href: "/dashboard",
        icon: <LayoutDashboard className="h-4 w-4" strokeWidth={1.75} />,
      },
      {
        label: "Analytics",
        href: "/analytics",
        icon: <BarChart3 className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "analytics:read",
      },
    ],
  },
  {
    title: "CRM & Sales",
    items: [
      {
        label: "Leads",
        href: "/crm/leads",
        icon: <Target className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "crm:read",
      },
      {
        label: "Contacts",
        href: "/crm/contacts",
        icon: <Users className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "crm:read",
      },
      {
        label: "Accounts",
        href: "/crm/accounts",
        icon: <Building2 className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "crm:read",
      },
      {
        label: "Pipeline",
        href: "/crm/deals",
        icon: <GitBranch className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "crm:read",
      },
      {
        label: "Tasks",
        href: "/tasks",
        icon: <CheckSquare className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "crm:read",
      },
    ],
  },
  {
    title: "Calls & AI",
    items: [
      {
        label: "Calls",
        href: "/calls",
        icon: <PhoneCall className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "crm:read",
      },
      {
        label: "Transcribe Queue",
        href: "/calls/recordings/queue",
        icon: <FileAudio2 className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "recording:read",
      },
      {
        label: "AI Approvals",
        href: "/ai/approvals",
        icon: <Bot className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "ai:review",
      },
    ],
  },
  {
    title: "Organization",
    items: [
      {
        label: "Team & Members",
        href: "/settings/team",
        icon: <Users className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "member:read",
      },
      {
        label: "Roles & RBAC",
        href: "/settings/roles",
        icon: <KeyRound className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "role:read",
      },
      {
        label: "AI Policy",
        href: "/settings/ai-policy",
        icon: <ShieldCheck className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "ai:policy_manage",
      },
      {
        label: "Integrations",
        href: "/settings/integrations",
        icon: <Plug className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "integration:manage",
      },
      {
        label: "Governance",
        href: "/settings/governance",
        icon: <ShieldAlert className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "governance:audit_read",
      },
      {
        label: "Settings",
        href: "/settings/organization",
        icon: <Settings className="h-4 w-4" strokeWidth={1.75} />,
        requiredPermission: "org:read",
      },
    ],
  },
];

export interface SidebarProps {
  permissions?: ReadonlySet<string>;
  collapsed: boolean;
  onToggleCollapse: () => void;
  mobileOpen: boolean;
  onCloseMobile: () => void;
  deviceConnectCode?: string | null;
}

export function Sidebar({
  permissions,
  collapsed,
  onToggleCollapse,
  mobileOpen,
  onCloseMobile,
  deviceConnectCode,
}: SidebarProps) {
  const pathname = usePathname();

  const isVisible = (item: NavItem) => {
    if (!item.requiredPermission || !permissions) return true;
    return permissions.has(item.requiredPermission);
  };

  const navContent = (
    <div className="dn-sidebar-surface flex h-full flex-col text-[var(--dn-color-text-on-sidebar)]">
      {/* Brand header */}
      <div className="flex h-[var(--dn-header-height)] items-center justify-between px-3.5">
        <Link
          href="/dashboard"
          className="flex items-center gap-2.5 font-semibold tracking-tight text-white"
        >
          <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-[rgb(255_255_255/18%)] text-[12px] font-bold text-[#F5C563]">
            DN
          </span>
          {!collapsed && <span className="text-[16px] font-semibold">DialNest</span>}
        </Link>

        <button
          type="button"
          onClick={onToggleCollapse}
          aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          className="hidden rounded-[6px] p-1 text-white/80 hover:bg-[var(--dn-color-sidebar-hover)] hover:text-white lg:inline-flex"
        >
          {collapsed ? (
            <ChevronRight className="h-4 w-4" aria-hidden="true" />
          ) : (
            <ChevronLeft className="h-4 w-4" aria-hidden="true" />
          )}
        </button>

        <button
          type="button"
          onClick={onCloseMobile}
          aria-label="Close navigation"
          className="rounded-[6px] p-1 text-white/80 hover:bg-[var(--dn-color-sidebar-hover)] hover:text-white lg:hidden"
        >
          <X className="h-4 w-4" aria-hidden="true" />
        </button>
      </div>

      {/* Grouped navigation */}
      <nav aria-label="Workspace navigation" className="dn-native-scroll flex-1 overflow-y-auto px-2.5 py-3">
        <div className="flex flex-col gap-4">
          {WORKSPACE_NAV_GROUPS.map((group) => {
            const visibleItems = group.items.filter(isVisible);
            if (visibleItems.length === 0) return null;

            return (
              <div key={group.title}>
                {!collapsed && (
                  <p className="mb-1.5 px-2.5 text-[10px] font-semibold tracking-wider text-white/65 uppercase">
                    {group.title}
                  </p>
                )}
                <ul className="flex flex-col gap-0.5">
                  {visibleItems.map((item) => {
                    const active =
                      pathname === item.href ||
                      (item.href !== "/dashboard" && pathname.startsWith(`${item.href}/`));
                    return (
                      <li key={item.href}>
                        <Link
                          href={item.href}
                          title={collapsed ? item.label : undefined}
                          aria-label={collapsed ? item.label : undefined}
                          onClick={onCloseMobile}
                          className={cn(
                            "group flex items-center gap-2.5 rounded-[var(--dn-radius-control)] px-2.5 py-2 text-[13px] font-medium transition-all duration-[var(--dn-motion-fast)]",
                            collapsed && "justify-center px-0",
                            active
                              ? "bg-[var(--dn-color-sidebar-active)] text-[var(--dn-color-text-strong)] shadow-xs"
                              : "text-white/90 hover:bg-[var(--dn-color-sidebar-hover)] hover:text-white",
                          )}
                        >
                          <span
                            className="shrink-0 transition-transform duration-[var(--dn-motion-fast)] group-hover:translate-x-0.5"
                            aria-hidden="true"
                          >
                            {item.icon}
                          </span>
                          {!collapsed && <span className="truncate">{item.label}</span>}
                        </Link>
                      </li>
                    );
                  })}
                </ul>
              </div>
            );
          })}
        </div>
      </nav>

      {/* Bottom warm copper/amber companion card matching dashboard.png */}
      {!collapsed && deviceConnectCode && (
        <div className="p-2.5">
          <div className="dn-sidebar-promo rounded-[11px] p-3 text-white shadow-xs">
            <p className="text-[11px] font-semibold opacity-95">Android Connect Code</p>
            <p className="dn-tabular mt-0.5 text-[15px] font-bold tracking-wider">
              {deviceConnectCode}
            </p>
            <Link
              href="/settings/organization"
              className="mt-2 inline-flex w-full items-center justify-center rounded-[6px] bg-white/95 px-2.5 py-1 text-[11px] font-semibold text-[var(--dn-color-text-strong)] hover:bg-white"
            >
              Pair Device →
            </Link>
          </div>
        </div>
      )}
    </div>
  );

  return (
    <>
      {/* Desktop rail */}
      <aside
        className={cn(
          "hidden shrink-0 transition-[width] duration-[var(--dn-motion-panel)] lg:block",
          collapsed
            ? "w-[var(--dn-sidebar-collapsed-width)]"
            : "w-[var(--dn-sidebar-width)]",
        )}
      >
        <div className="sticky top-0 h-screen">{navContent}</div>
      </aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-50 flex lg:hidden"
          role="dialog"
          aria-modal="true"
          aria-label="Mobile navigation"
        >
          <div
            className="fixed inset-0 bg-[rgb(18_53_83/40%)]"
            onClick={onCloseMobile}
            aria-hidden="true"
          />
          <div className="relative z-10 h-full w-[var(--dn-sidebar-width)] shadow-[var(--dn-shadow-popover)]">
            {navContent}
          </div>
        </div>
      )}
    </>
  );
}
