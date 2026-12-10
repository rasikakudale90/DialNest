import Link from "next/link";
import { Card, CardHeader, CardTitle } from "@/components/ui/Card";

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-[var(--dn-color-app-bg)] px-4 py-10">
      <div className="mx-auto max-w-3xl space-y-4">
        <Link href="/" className="text-[12.5px] font-medium text-[var(--dn-color-primary)] hover:underline">
          ← Back to DialNest
        </Link>
        <Card>
          <CardHeader>
            <CardTitle>DialNest Terms of Service</CardTitle>
          </CardHeader>
          <div className="space-y-3 text-[13px] text-[var(--dn-color-text-primary)]">
            <p>
              Organizations using DialNest are responsible for obtaining lawful recording consent
              and complying with applicable telecommunications and privacy regulations.
            </p>
            <p className="text-[var(--dn-color-text-secondary)]">
              Note: Final legal terms copy is pending qualified legal review prior to production
              pilot launch.
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
}
