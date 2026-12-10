export interface Lead {
  id: string;
  organization_id: string;
  full_name: string;
  phone: string | null;
  normalized_phone: string | null;
  email: string | null;
  title: string | null;
  disposition: string | null;
  owner_membership_id: string | null;
  is_archived: boolean;
  version: number;
}

export interface Contact {
  id: string;
  organization_id: string;
  account_id: string | null;
  full_name: string;
  phone: string | null;
  normalized_phone: string | null;
  email: string | null;
  owner_membership_id: string | null;
  merged_into_contact_id: string | null;
  is_archived: boolean;
  version: number;
}

export interface Account {
  id: string;
  organization_id: string;
  name: string;
  industry: string | null;
  website: string | null;
  phone: string | null;
  owner_membership_id: string | null;
  is_archived: boolean;
  version: number;
}

export interface PipelineStage {
  id: string;
  name: string;
  position: number;
  is_closed_won: boolean;
  is_closed_lost: boolean;
}

export interface Pipeline {
  id: string;
  name: string;
  entity_type: string;
  is_default: boolean;
  stages: PipelineStage[];
}

export interface Opportunity {
  id: string;
  organization_id: string;
  pipeline_id: string;
  stage_id: string;
  title: string;
  amount_minor: number | null;
  currency_code: string;
  expected_close_date: string | null;
  account_id: string | null;
  contact_id: string | null;
  owner_membership_id: string | null;
  version: number;
}

export interface Task {
  id: string;
  organization_id: string;
  title: string;
  status: string;
  priority: string;
  due_at: string | null;
  assigned_to_membership_id: string | null;
  entity_type: string | null;
  entity_id: string | null;
  source: string;
  version: number;
}

export interface TimelineItem {
  id?: string;
  kind: string;
  title?: string;
  summary?: string;
  occurred_at: string;
  actor_membership_id?: string | null;
  metadata?: Record<string, unknown>;
}

export interface AnalyticsSummary {
  scope: string;
  freshness_utc: string;
  period: { from: string | null; to: string | null };
  pipeline: {
    total_deals: number;
    by_stage: Record<string, { count: number; amount_minor: number }>;
  };
  calls_and_recordings: {
    total_calls: number;
    connected_calls: number;
    total_talk_seconds: number | null;
    talk_time_status: "measured" | "unavailable";
    recordings_total: number;
    recordings_completed: number;
    recordings_failed: number;
    calls_without_recording: number;
  };
  tasks: {
    total_tasks: number;
    overdue_tasks: number;
    open_tasks?: number;
    completed_tasks?: number;
  };
}
