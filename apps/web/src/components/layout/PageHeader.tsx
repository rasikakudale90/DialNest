import * as React from "react";

export interface PageHeaderProps {
  title: string;
  description?: string;
  breadcrumb?: string;
  actions?: React.ReactNode;
}

export function PageHeader({ title, description, breadcrumb, actions }: PageHeaderProps) {
  return (
    <div className="mb-3 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
      <div className="min-w-0">
        <h1 className="text-[20px] font-semibold leading-tight tracking-tight text-[var(--dn-color-text-strong)]">
          {title}
        </h1>
        {description && (
          <p className="mt-0.5 text-[12px] text-[var(--dn-color-text-secondary)]">
            {description}
          </p>
        )}
      </div>
      <div className="flex flex-wrap items-center gap-3">
        {breadcrumb && (
          <span className="hidden text-[11.5px] text-[var(--dn-color-text-secondary)] md:inline">
            {breadcrumb}
          </span>
        )}
        {actions}
      </div>
    </div>
  );
}
