import * as React from "react";
import { AlertTriangle, Inbox, Lock, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";

export interface EmptyStateProps {
  title: string;
  description: string;
  action?: React.ReactNode;
  icon?: React.ReactNode;
}

export function EmptyState({ title, description, action, icon }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center px-6 py-10 text-center">
      <div className="mb-3 flex h-10 w-10 items-center justify-center rounded-full border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] text-[var(--dn-color-text-secondary)]">
        {icon ?? <Inbox className="h-5 w-5" aria-hidden="true" />}
      </div>
      <h3 className="text-[14px] font-semibold text-[var(--dn-color-text-strong)]">{title}</h3>
      <p className="mt-1 max-w-md text-[12.5px] text-[var(--dn-color-text-secondary)]">
        {description}
      </p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export interface ErrorPanelProps {
  title?: string;
  message: string;
  requestId?: string;
  onRetry?: () => void;
}

export function ErrorPanel({
  title = "Unable to load data",
  message,
  requestId,
  onRetry,
}: ErrorPanelProps) {
  return (
    <Card className="border-[rgb(198_83_83/35%)] bg-[var(--dn-color-danger-subtle)]">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3">
          <AlertTriangle
            className="mt-0.5 h-5 w-5 shrink-0 text-[var(--dn-color-danger)]"
            aria-hidden="true"
          />
          <div>
            <h3 className="text-[13.5px] font-semibold text-[var(--dn-color-text-strong)]">
              {title}
            </h3>
            <p className="mt-0.5 text-[12.5px] text-[var(--dn-color-text-primary)]">{message}</p>
            {requestId && (
              <p className="dn-tabular mt-1 text-[11px] text-[var(--dn-color-text-secondary)]">
                Request ID: {requestId}
              </p>
            )}
          </div>
        </div>
        {onRetry && (
          <Button
            size="sm"
            variant="secondary"
            onClick={onRetry}
            leftIcon={<RefreshCw className="h-3.5 w-3.5" />}
          >
            Retry
          </Button>
        )}
      </div>
    </Card>
  );
}

export function PermissionDenied({
  title = "Access restricted",
  description = "Your active role does not include permission to view or perform this action.",
}: {
  title?: string;
  description?: string;
}) {
  return (
    <Card className="mx-auto max-w-lg text-center">
      <div className="mx-auto mb-3 flex h-10 w-10 items-center justify-center rounded-full bg-[var(--dn-color-warning-subtle)] text-[var(--dn-color-accent-warm)]">
        <Lock className="h-5 w-5" aria-hidden="true" />
      </div>
      <h2 className="text-[15px] font-semibold text-[var(--dn-color-text-strong)]">{title}</h2>
      <p className="mt-1 text-[12.5px] text-[var(--dn-color-text-secondary)]">{description}</p>
    </Card>
  );
}
