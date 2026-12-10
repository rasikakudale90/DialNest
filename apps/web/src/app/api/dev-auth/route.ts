import crypto from "node:crypto";
import { NextResponse } from "next/server";

export async function POST(request: Request) {
  if (process.env.LOCAL_DEV_AUTH !== "true") {
    return NextResponse.json(
      { error: { code: "NOT_FOUND", message: "Local dev auth is disabled." } },
      { status: 404 },
    );
  }

  const secret = process.env.AUTH_JWT_SECRET;
  if (!secret || secret.length < 32) {
    return NextResponse.json(
      { error: { code: "CONFIG_ERROR", message: "AUTH_JWT_SECRET is not configured." } },
      { status: 500 },
    );
  }

  let body: { email?: string; fullName?: string };
  try {
    body = (await request.json()) as { email?: string; fullName?: string };
  } catch {
    return NextResponse.json(
      { error: { code: "BAD_REQUEST", message: "Invalid JSON body." } },
      { status: 400 },
    );
  }

  const email = (body.email ?? "").trim().toLowerCase();
  const fullName = (body.fullName ?? "").trim() || email.split("@")[0] || "DialNest User";
  if (!email || !email.includes("@")) {
    return NextResponse.json(
      { error: { code: "VALIDATION_ERROR", message: "Please enter a valid work email." } },
      { status: 422 },
    );
  }

  const sub = `local-${crypto.createHash("sha256").update(email).digest("hex").slice(0, 16)}`;
  const now = Math.floor(Date.now() / 1000);
  const header = Buffer.from(JSON.stringify({ alg: "HS256", typ: "JWT" })).toString("base64url");
  const payload = Buffer.from(
    JSON.stringify({
      sub,
      email,
      user_metadata: { full_name: fullName },
      iss: process.env.AUTH_ISSUER_URL || "https://your-project-ref.supabase.co/auth/v1",
      aud: "authenticated",
      iat: now,
      exp: now + 86_400,
    }),
  ).toString("base64url");
  const signature = crypto
    .createHmac("sha256", secret)
    .update(`${header}.${payload}`)
    .digest("base64url");

  return NextResponse.json({ access_token: `${header}.${payload}.${signature}` });
}
