"use client";

import { useParams } from "next/navigation";
import { RecordTimelineView } from "@/components/crm/RecordTimelineView";

export default function LeadDetailPage() {
  const params = useParams<{ id: string }>();
  return <RecordTimelineView entityType="lead" entityId={params.id} backHref="/crm/leads" />;
}
