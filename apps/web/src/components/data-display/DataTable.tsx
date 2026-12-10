import * as React from "react";
import { Card } from "@/components/ui/Card";
import { TableSkeleton } from "@/components/feedback/Skeleton";
import { EmptyState, ErrorPanel } from "@/components/feedback/StatePanels";
import { cn } from "@/lib/cn";

export interface DataTableColumn<T> {
  key: string;
  header: string;
  align?: "left" | "right";
  className?: string;
  render: (row: T) => React.ReactNode;
}

export interface DataTableProps<T> {
  columns: DataTableColumn<T>[];
  rows: T[];
  rowKey: (row: T) => string;
  loading?: boolean;
  error?: string | null;
  onRetry?: () => void;
  emptyTitle?: string;
  emptyDescription?: string;
  emptyAction?: React.ReactNode;
  onRowClick?: (row: T) => void;
  footer?: React.ReactNode;
}

export function DataTable<T>({
  columns,
  rows,
  rowKey,
  loading = false,
  error = null,
  onRetry,
  emptyTitle = "No records found",
  emptyDescription = "Adjust your filters or create a new record to get started.",
  emptyAction,
  onRowClick,
  footer,
}: DataTableProps<T>) {
  if (error) {
    return <ErrorPanel message={error} onRetry={onRetry} />;
  }

  return (
    <Card padding="none" className="overflow-hidden">
      {loading ? (
        <TableSkeleton rows={5} cols={Math.max(3, columns.length)} />
      ) : rows.length === 0 ? (
        <EmptyState
          title={emptyTitle}
          description={emptyDescription}
          action={emptyAction}
        />
      ) : (
        <div className="dn-native-scroll overflow-x-auto">
          <table className="w-full border-collapse text-left text-[12.5px]">
            <thead>
              <tr className="border-b border-[var(--dn-color-divider)] bg-[var(--dn-palette-canvas)]">
                {columns.map((col) => (
                  <th
                    key={col.key}
                    scope="col"
                    className={cn(
                      "px-4 py-2.5 text-[11px] font-semibold text-[var(--dn-color-text-secondary)]",
                      col.align === "right" && "text-right",
                      col.className,
                    )}
                  >
                    {col.header}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[var(--dn-color-divider)]">
              {rows.map((row) => (
                <tr
                  key={rowKey(row)}
                  onClick={onRowClick ? () => onRowClick(row) : undefined}
                  className={cn(
                    "transition-colors duration-[var(--dn-motion-fast)] hover:bg-[var(--dn-palette-canvas)]",
                    onRowClick && "cursor-pointer",
                  )}
                >
                  {columns.map((col) => (
                    <td
                      key={col.key}
                      className={cn(
                        "px-4 py-2.5 text-[var(--dn-color-text-primary)]",
                        col.align === "right" && "dn-tabular text-right",
                        col.className,
                      )}
                    >
                      {col.render(row)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {!loading && rows.length > 0 && footer}
    </Card>
  );
}
