"use client";

import * as React from "react";
import { X } from "lucide-react";
import { cn } from "@/lib/cn";

export interface SlideOverDrawerProps {
  open: boolean;
  onClose: () => void;
  title: string;
  subtitle?: string;
  headerBadge?: React.ReactNode;
  size?: "md" | "lg";
  children: React.ReactNode;
  footer?: React.ReactNode;
}

export function SlideOverDrawer({
  open,
  onClose,
  title,
  subtitle,
  headerBadge,
  size = "lg",
  children,
  footer,
}: SlideOverDrawerProps) {
  const titleId = React.useId();

  React.useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end bg-[rgb(18_53_83/35%)]"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        className={cn(
          "flex h-full w-full flex-col border-l border-[var(--dn-color-border-card)] bg-[var(--dn-color-card)] shadow-[var(--dn-shadow-popover)]",
          size === "md" ? "sm:max-w-[480px]" : "sm:max-w-[640px]",
        )}
      >
        <div className="flex items-start justify-between gap-3 border-b border-[var(--dn-color-divider)] px-5 py-3.5">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <h2
                id={titleId}
                className="truncate text-[16px] font-semibold text-[var(--dn-color-text-strong)]"
              >
                {title}
              </h2>
              {headerBadge}
            </div>
            {subtitle && (
              <p className="dn-tabular mt-0.5 truncate text-[12px] text-[var(--dn-color-text-secondary)]">
                {subtitle}
              </p>
            )}
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close drawer"
            className="rounded-[var(--dn-radius-control)] p-1.5 text-[var(--dn-color-text-secondary)] hover:bg-[var(--dn-palette-canvas)] hover:text-[var(--dn-color-text-strong)]"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        <div className="dn-native-scroll flex-1 overflow-y-auto px-5 py-4">{children}</div>

        {footer && (
          <div className="flex items-center justify-between gap-2 border-t border-[var(--dn-color-divider)] bg-[var(--dn-palette-canvas)] px-5 py-3">
            {footer}
          </div>
        )}
      </div>
    </div>
  );
}
