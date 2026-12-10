import Link from "next/link";
import { Card, CardHeader, CardTitle } from "@/components/ui/Card";

export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-[var(--dn-color-app-bg)] px-4 py-10">
      <div className="mx-auto max-w-3xl space-y-4">
        <Link href="/" className="text-[12.5px] font-medium text-[var(--dn-color-primary)] hover:underline">
          ← Back to DialNest
        </Link>
        <Card>
          <CardHeader>
            <CardTitle>DialNest Privacy &amp; Data Governance Notice</CardTitle>
          </CardHeader>
          <div className="space-y-3 text-[13px] text-[var(--dn-color-text-primary)]">
            <p>
              DialNest enforces strict tenant isolation via PostgreSQL Row-Level Security, private
              signed object storage for call recordings, configurable retention policies, legal
              holds, and excluded phone-number controls.
            </p>
            <p className="text-[var(--dn-color-text-secondary)]">
              Note: Final legal privacy notice copy is pending qualified legal review prior to
              production pilot launch (FR-GOV-005).
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
}
