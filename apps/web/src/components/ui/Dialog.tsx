"use client";

import * as React from "react";
import { X } from "lucide-react";
import { cn } from "@/lib/cn";

export interface DialogProps {
  open: boolean;
  onClose: () => void;
  title: string;
  description?: string;
  children: React.ReactNode;
  footer?: React.ReactNode;
  maxWidthClass?: string;
}

export function Dialog({
  open,
  onClose,
  title,
  description,
  children,
  footer,
  maxWidthClass = "max-w-lg",
}: DialogProps) {
  const titleId = React.useId();

  React.useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        onClose();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[rgb(18_53_83/35%)] p-4"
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
          "dn-card dn-native-scroll max-h-[90vh] w-full overflow-y-auto shadow-[var(--dn-shadow-popover)]",
          maxWidthClass,
        )}
      >
        <div className="flex items-start justify-between gap-4 border-b border-[var(--dn-color-divider)] px-5 py-3.5">
          <div>
            <h2
              id={titleId}
              className="text-[15px] font-semibold text-[var(--dn-color-text-strong)]"
            >
              {title}
            </h2>
            {description && (
              <p className="mt-0.5 text-[12px] text-[var(--dn-color-text-secondary)]">
                {description}
              </p>
            )}
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close dialog"
            className="rounded-[var(--dn-radius-control)] p-1 text-[var(--dn-color-text-secondary)] hover:bg-[var(--dn-palette-canvas)] hover:text-[var(--dn-color-text-strong)]"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        <div className="px-5 py-4">{children}</div>

        {footer && (
          <div className="flex items-center justify-end gap-2 border-t border-[var(--dn-color-divider)] px-5 py-3">
            {footer}
          </div>
        )}
      </div>
    </div>
  );
}
