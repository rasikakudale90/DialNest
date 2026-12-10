export type AuthMode = "local" | "supabase";
export type DashboardPeriod = "7d" | "30d" | "all";

export const webEnv = {
  appName: process.env.NEXT_PUBLIC_APP_NAME || "DialNest",
  apiBaseUrl:
    process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/+$/, "") || "http://localhost:8000",
  authMode: (process.env.NEXT_PUBLIC_AUTH_MODE === "supabase" ? "supabase" : "local") as AuthMode,
  supabaseUrl: process.env.NEXT_PUBLIC_SUPABASE_URL || "",
  supabaseAnonKey: process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || "",
  defaultLocale: process.env.NEXT_PUBLIC_DEFAULT_LOCALE || "en-IN",
  defaultTimezone: process.env.NEXT_PUBLIC_DEFAULT_TIMEZONE || "Asia/Kolkata",
  defaultCurrency: process.env.NEXT_PUBLIC_DEFAULT_CURRENCY || "INR",
  enableMotion: process.env.NEXT_PUBLIC_ENABLE_MOTION !== "false",
  enableHoverSpotlight: process.env.NEXT_PUBLIC_ENABLE_HOVER_SPOTLIGHT !== "false",
  requireOrgPassword: process.env.NEXT_PUBLIC_REQUIRE_ORG_PASSWORD !== "false",
  defaultDashboardPeriod: (["7d", "30d", "all"].includes(
    process.env.NEXT_PUBLIC_DEFAULT_DASHBOARD_PERIOD || "",
  )
    ? process.env.NEXT_PUBLIC_DEFAULT_DASHBOARD_PERIOD
    : "30d") as DashboardPeriod,
} as const;
