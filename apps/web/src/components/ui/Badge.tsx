import * as React from "react";
import { cn } from "@/lib/cn";

export type BadgeTone = "neutral" | "primary" | "success" | "warning" | "danger" | "info";

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  tone?: BadgeTone;
  icon?: React.ReactNode;
}

const toneClasses: Record<BadgeTone, string> = {
  neutral:
    "bg-[var(--dn-palette-canvas)] text-[var(--dn-color-text-primary)] border-[var(--dn-color-border-card)]",
  primary:
    "bg-[var(--dn-color-primary-subtle)] text-[var(--dn-color-primary)] border-[rgb(37_55_185/24%)]",
  success:
    "bg-[var(--dn-color-success-subtle)] text-[var(--dn-color-success)] border-[rgb(33_134_91/28%)]",
  warning:
    "bg-[var(--dn-color-warning-subtle)] text-[var(--dn-color-accent-warm)] border-[rgb(189_121_69/30%)]",
  danger:
    "bg-[var(--dn-color-danger-subtle)] text-[var(--dn-color-danger)] border-[rgb(198_83_83/28%)]",
  info:
    "bg-[var(--dn-color-info-subtle)] text-[var(--dn-color-info)] border-[rgb(71_127_153/28%)]",
};

export function Badge({
  className,
  tone = "neutral",
  icon,
  children,
  ...props
}: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-[var(--dn-radius-pill)] border px-2 py-0.5 text-[11px] font-medium leading-4",
        toneClasses[tone],
        className,
      )}
      {...props}
    >
      {icon && (
        <span className="inline-flex shrink-0" aria-hidden="true">
          {icon}
        </span>
      )}
      {children}
    </span>
  );
}
