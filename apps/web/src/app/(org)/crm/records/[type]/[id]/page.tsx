"use client";

import { useParams } from "next/navigation";
import { RecordTimelineView } from "@/components/crm/RecordTimelineView";

export default function RecordTimelinePage() {
  const params = useParams<{ type: string; id: string }>();
  return <RecordTimelineView entityType={params.type} entityId={params.id} />;
}
