"use client";

import * as React from "react";
import { apiFetch } from "@/lib/api/client";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardHeader, CardTitle } from "@/components/ui/Card";
import { ErrorPanel } from "@/components/feedback/StatePanels";
import { Skeleton } from "@/components/feedback/Skeleton";

export default function PlatformOperationsPage() {
  const [data, setData] = React.useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const load = React.useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<Record<string, unknown>>("/api/v1/platform/operations/overview", {
        skipOrgHeader: true,
      });
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load platform operations.");
    } finally {
      setLoading(false);
    }
  }, []);

  React.useEffect(() => {
    void load();
  }, [load]);

  return (
    <div className="space-y-4">
      <PageHeader
        title="Platform Operations"
        description="Aggregate worker queue depth, dead-letter jobs, and system health."
      />
      {error && <ErrorPanel message={error} onRetry={() => void load()} />}
      <Card>
        <CardHeader>
          <CardTitle>Operational Snapshot</CardTitle>
        </CardHeader>
        {loading ? (
          <Skeleton className="h-24 w-full" />
        ) : (
          <pre className="dn-native-scroll overflow-auto rounded bg-[var(--dn-palette-canvas)] p-3 text-[12px]">
            {JSON.stringify(data, null, 2)}
          </pre>
        )}
      </Card>
    </div>
  );
}
