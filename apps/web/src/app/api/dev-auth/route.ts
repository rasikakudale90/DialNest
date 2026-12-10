import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { NextResponse } from "next/server";

interface StoredDevUser {
  email: string;
  fullName: string;
  salt: string;
  passwordHash: string;
}

function getStorePath(): string {
  const dir = path.resolve(process.cwd(), "..", "..", "local_storage");
  fs.mkdirSync(dir, { recursive: true });
  return path.join(dir, ".dev_users.json");
}

function readUsers(): Record<string, StoredDevUser> {
  const file = getStorePath();
  if (!fs.existsSync(file)) return {};
  try {
    return JSON.parse(fs.readFileSync(file, "utf-8")) as Record<string, StoredDevUser>;
  } catch {
    return {};
  }
}

function writeUsers(users: Record<string, StoredDevUser>): void {
  fs.writeFileSync(getStorePath(), JSON.stringify(users, null, 2), "utf-8");
}

function hashPassword(password: string, salt: string): string {
  return crypto.scryptSync(password, salt, 32).toString("hex");
}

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

  let body: { mode?: "signin" | "signup"; email?: string; password?: string; fullName?: string };
  try {
    body = (await request.json()) as {
      mode?: "signin" | "signup";
      email?: string;
      password?: string;
      fullName?: string;
    };
  } catch {
    return NextResponse.json(
      { error: { code: "BAD_REQUEST", message: "Invalid JSON body." } },
      { status: 400 },
    );
  }

  const mode = body.mode === "signup" ? "signup" : "signin";
  const email = (body.email ?? "").trim().toLowerCase();
  const password = body.password ?? "";
  const fullName = (body.fullName ?? "").trim() || email.split("@")[0] || "DialNest User";

  if (!email || !email.includes("@")) {
    return NextResponse.json(
      { error: { code: "VALIDATION_ERROR", message: "Please enter a valid work email." } },
      { status: 422 },
    );
  }
  if (password.length < 8) {
    return NextResponse.json(
      {
        error: {
          code: "VALIDATION_ERROR",
          message: "Password must be at least 8 characters long.",
        },
      },
      { status: 422 },
    );
  }

  const users = readUsers();
  const existing = users[email];

  if (mode === "signup") {
    if (existing) {
      return NextResponse.json(
        {
          error: {
            code: "CONFLICT",
            message: "An account with this email already exists. Please Sign In.",
          },
        },
        { status: 409 },
      );
    }
    const salt = crypto.randomBytes(16).toString("hex");
    users[email] = {
      email,
      fullName,
      salt,
      passwordHash: hashPassword(password, salt),
    };
    writeUsers(users);
  } else {
    if (!existing) {
      return NextResponse.json(
        {
          error: {
            code: "UNAUTHORIZED",
            message: "Account not found. Please switch to Sign Up to create your account.",
          },
        },
        { status: 401 },
      );
    }
    const candidateHash = hashPassword(password, existing.salt);
    if (!crypto.timingSafeEqual(Buffer.from(candidateHash, "hex"), Buffer.from(existing.passwordHash, "hex"))) {
      return NextResponse.json(
        { error: { code: "UNAUTHORIZED", message: "Incorrect email or password." } },
        { status: 401 },
      );
    }
  }

  const resolvedName = existing?.fullName || fullName;
  const sub = `local-${crypto.createHash("sha256").update(email).digest("hex").slice(0, 16)}`;
  const now = Math.floor(Date.now() / 1000);
  const header = Buffer.from(JSON.stringify({ alg: "HS256", typ: "JWT" })).toString("base64url");
  const payload = Buffer.from(
    JSON.stringify({
      sub,
      email,
      user_metadata: { full_name: resolvedName },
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
