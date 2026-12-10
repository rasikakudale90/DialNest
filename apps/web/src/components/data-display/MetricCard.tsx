import * as React from "react";
import { Card } from "@/components/ui/Card";
import { Badge, BadgeTone } from "@/components/ui/Badge";
import { Skeleton } from "@/components/feedback/Skeleton";
import { cn } from "@/lib/cn";

export interface MetricCardProps {
  label: string;
  value: string | number | null | undefined;
  context?: string;
  badgeText?: string;
  badgeTone?: BadgeTone;
  icon?: React.ReactNode;
  loading?: boolean;
  unavailableLabel?: string;
  className?: string;
}

export function MetricCard({
  label,
  value,
  context,
  badgeText,
  badgeTone = "neutral",
  icon,
  loading = false,
  unavailableLabel = "Unavailable",
  className,
}: MetricCardProps) {
  return (
    <Card className={cn("flex flex-col justify-between gap-2.5", className)}>
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-semibold tracking-wide text-[var(--dn-color-text-secondary)]">
          {label}
        </span>
        {icon && (
          <span className="text-[var(--dn-color-text-secondary)]" aria-hidden="true">
            {icon}
          </span>
        )}
      </div>

      {loading ? (
        <Skeleton className="h-7 w-24" />
      ) : value === null || value === undefined ? (
        <div className="text-[14px] font-medium text-[var(--dn-color-text-secondary)]">
          {unavailableLabel}
        </div>
      ) : (
        <div className="dn-tabular text-[24px] font-bold leading-none tracking-tight text-[var(--dn-color-text-strong)]">
          {value}
        </div>
      )}

      {(context || badgeText) && (
        <div className="flex flex-wrap items-center justify-between gap-1.5">
          {context && (
            <span className="text-[11px] text-[var(--dn-color-text-secondary)]">{context}</span>
          )}
          {badgeText && <Badge tone={badgeTone}>{badgeText}</Badge>}
        </div>
      )}
    </Card>
  );
}
