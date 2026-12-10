"use client";

import { useParams } from "next/navigation";
import { RecordTimelineView } from "@/components/crm/RecordTimelineView";

export default function ContactDetailPage() {
  const params = useParams<{ id: string }>();
  return <RecordTimelineView entityType="contact" entityId={params.id} backHref="/crm/contacts" />;
}
