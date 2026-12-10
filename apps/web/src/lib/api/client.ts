import { ApiErrorEnvelope, ApiFieldError } from "./types";
import {
  clearSession,
  getAccessToken,
  getActiveOrganizationId,
  getSupportGrantId,
} from "@/lib/auth/session-store";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/+$/, "") || "http://localhost:8000";

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly requestId?: string;
  readonly fieldErrors: ApiFieldError[];

  constructor(
    status: number,
    code: string,
    message: string,
    requestId?: string,
    fieldErrors: ApiFieldError[] = [],
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.requestId = requestId;
    this.fieldErrors = fieldErrors;
  }
}

let unauthorizedHandler: (() => void) | null = null;

export function setUnauthorizedHandler(handler: (() => void) | null): void {
  unauthorizedHandler = handler;
}

export interface ApiFetchOptions extends Omit<RequestInit, "body"> {
  body?: unknown;
  organizationId?: string | null;
  skipOrgHeader?: boolean;
  idempotencyKey?: string;
}

export async function apiFetch<T>(
  path: string,
  options: ApiFetchOptions = {},
): Promise<T> {
  const {
    body,
    headers: customHeaders,
    organizationId,
    skipOrgHeader = false,
    idempotencyKey,
    ...init
  } = options;

  const headers = new Headers(customHeaders);
  const token = getAccessToken();
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const orgId = organizationId !== undefined ? organizationId : getActiveOrganizationId();
  if (!skipOrgHeader && orgId && !headers.has("X-Organization-Id")) {
    headers.set("X-Organization-Id", orgId);
  }

  const supportGrantId = getSupportGrantId();
  if (supportGrantId && !headers.has("X-Support-Grant-Id")) {
    headers.set("X-Support-Grant-Id", supportGrantId);
  }

  if (idempotencyKey) {
    headers.set("Idempotency-Key", idempotencyKey);
  }

  let serializedBody: BodyInit | undefined;
  if (body !== undefined) {
    if (body instanceof FormData || body instanceof Blob || typeof body === "string") {
      serializedBody = body as BodyInit;
    } else {
      if (!headers.has("Content-Type")) {
        headers.set("Content-Type", "application/json");
      }
      serializedBody = JSON.stringify(body);
    }
  }

  const url = path.startsWith("http") ? path : `${API_BASE_URL}${path}`;
  const response = await fetch(url, {
    ...init,
    headers,
    body: serializedBody,
  });

  if (!response.ok) {
    let envelope: Partial<ApiErrorEnvelope> | null = null;
    try {
      envelope = (await response.json()) as Partial<ApiErrorEnvelope>;
    } catch {
      envelope = null;
    }

    if (response.status === 401) {
      clearSession();
      unauthorizedHandler?.();
    }

    const err = envelope?.error;
    const fieldDetails =
      err?.field_errors && err.field_errors.length > 0
        ? err.field_errors
            .map((fe) => `${fe.field.replace(/^body\./, "")}: ${fe.message}`)
            .join(" · ")
        : "";
    throw new ApiError(
      response.status,
      err?.code ?? `HTTP_${response.status}`,
      fieldDetails || err?.message || `Request failed with status ${response.status}`,
      err?.request_id,
      err?.field_errors ?? [],
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const contentType = response.headers.get("content-type") ?? "";
  if (contentType.includes("application/json")) {
    return (await response.json()) as T;
  }
  return (await response.text()) as unknown as T;
}

export async function apiDownload(path: string, filename: string): Promise<void> {
  const csvText = await apiFetch<string>(path);
  const blob = new Blob([csvText], { type: "text/csv;charset=utf-8;" });
  const objectUrl = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = objectUrl;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(objectUrl);
}
