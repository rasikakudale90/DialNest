"use client";

import * as React from "react";
import { cn } from "@/lib/cn";

export interface TabItem {
  id: string;
  label: string;
  count?: number;
}

export interface TabsProps {
  items: TabItem[];
  activeId: string;
  onChange: (id: string) => void;
  className?: string;
}

export function Tabs({ items, activeId, onChange, className }: TabsProps) {
  return (
    <div
      role="tablist"
      className={cn(
        "inline-flex flex-wrap items-center gap-1 rounded-[var(--dn-radius-control)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-1",
        className,
      )}
    >
      {items.map((item) => {
        const active = item.id === activeId;
        return (
          <button
            key={item.id}
            role="tab"
            type="button"
            aria-selected={active}
            onClick={() => onChange(item.id)}
            className={cn(
              "inline-flex items-center gap-1.5 rounded-[5px] px-3 py-1.5 text-[12px] font-medium transition-colors duration-[var(--dn-motion-fast)]",
              active
                ? "bg-[var(--dn-color-card)] text-[var(--dn-color-text-strong)] shadow-xs"
                : "text-[var(--dn-color-text-secondary)] hover:text-[var(--dn-color-text-strong)]",
            )}
          >
            <span>{item.label}</span>
            {typeof item.count === "number" && (
              <span
                className={cn(
                  "dn-tabular rounded-full px-1.5 py-0 text-[10px]",
                  active
                    ? "bg-[var(--dn-color-primary-subtle)] text-[var(--dn-color-primary)]"
                    : "bg-[rgb(133_134_175/16%)] text-[var(--dn-color-text-secondary)]",
                )}
              >
                {item.count}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
