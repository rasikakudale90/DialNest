"use client";

import { useParams } from "next/navigation";
import { RecordTimelineView } from "@/components/crm/RecordTimelineView";

export default function AccountDetailPage() {
  const params = useParams<{ id: string }>();
  return <RecordTimelineView entityType="account" entityId={params.id} backHref="/crm/accounts" />;
}
