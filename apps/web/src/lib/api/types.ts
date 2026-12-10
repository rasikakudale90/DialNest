export interface ApiFieldError {
  field: string;
  message: string;
  code: string;
}

export interface ApiErrorBody {
  code: string;
  message: string;
  request_id: string;
  field_errors: ApiFieldError[];
}

export interface ApiErrorEnvelope {
  error: ApiErrorBody;
}

export interface AuthUser {
  id: string;
  email: string;
  full_name: string;
  is_platform_super_admin: boolean;
  is_active: boolean;
}

export interface OrganizationSummary {
  id: string;
  name: string;
  slug: string;
  lifecycle_state: string;
}

export interface OrganizationDetail extends OrganizationSummary {
  country_code: string;
  locale: string;
  timezone: string;
  working_days: string[];
  working_start_time: string;
  working_end_time: string;
  device_connect_code: string;
}

export interface ActiveContext {
  organization_id: string;
  membership_id: string | null;
  team_id: string | null;
  effective_scope: "self" | "assigned" | "team" | "hierarchy" | "organization";
  effective_permissions: string[];
  is_support_grant: boolean;
}

export interface AuthMeResponse {
  user: AuthUser;
  organizations: OrganizationSummary[];
  active_context: ActiveContext | null;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}
