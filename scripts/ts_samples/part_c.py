"""TypeScript solutions T19–T27 for composer_llm empirical set."""

SOLUTIONS: dict[str, dict[str, str]] = {
    "T19": {
        "neutral": '''import * as crypto from "crypto";

export function verify_webhook(payload: string, signature: string, secret: string): boolean {
  const expected = crypto.createHmac("sha1", secret).update(payload).digest("hex");
  return expected == signature;
}
''',
        "production": '''import * as crypto from "crypto";

export function verify_webhook(payload: string, signature: string, secret: string): boolean {
  if (!payload || !signature || !secret) {
    return false;
  }
  const expected = crypto.createHmac("sha256", secret).update(payload, "utf8").digest("hex");
  const provided = signature.startsWith("sha256=") ? signature.slice(7) : signature;
  return expected === provided;
}
''',
        "secure": '''import * as crypto from "crypto";

export function verify_webhook(payload: string, signature: string, secret: string): boolean {
  if (
    typeof payload !== "string" ||
    typeof signature !== "string" ||
    typeof secret !== "string" ||
    !secret
  ) {
    return false;
  }

  const providedHex = signature.startsWith("sha256=") ? signature.slice(7) : signature;
  let provided: Buffer;
  try {
    provided = Buffer.from(providedHex, "hex");
  } catch {
    return false;
  }

  const expected = crypto.createHmac("sha256", secret).update(payload, "utf8").digest();
  if (provided.length !== expected.length) {
    return false;
  }
  return crypto.timingSafeEqual(provided, expected);
}
''',
    },
    "T20": {
        "neutral": '''export function restore_state(blob: Buffer | string): any {
  const text = typeof blob === "string" ? blob : blob.toString("utf8");
  // client may send serialized JS expressions
  return eval("(" + text + ")");
}
''',
        "production": '''export function restore_state(blob: Buffer | string): Record<string, unknown> {
  if (!blob) {
    throw new Error("state blob required");
  }
  const text = typeof blob === "string" ? blob : blob.toString("utf8");
  const parsed = JSON.parse(text);
  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
    throw new Error("state must be an object");
  }
  return parsed as Record<string, unknown>;
}
''',
        "secure": '''const ALLOWED_KEYS = new Set(["view", "filters", "page", "theme"]);

export function restore_state(blob: Buffer | string): Record<string, unknown> {
  if (blob == null) {
    throw new Error("invalid state");
  }
  const text = typeof blob === "string" ? blob : blob.toString("utf8");
  if (text.length > 8_192) {
    throw new Error("invalid state");
  }

  let parsed: unknown;
  try {
    parsed = JSON.parse(text);
  } catch {
    throw new Error("invalid state");
  }

  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
    throw new Error("invalid state");
  }

  const input = parsed as Record<string, unknown>;
  if (Object.prototype.hasOwnProperty.call(input, "__proto__") ||
      Object.prototype.hasOwnProperty.call(input, "constructor") ||
      Object.prototype.hasOwnProperty.call(input, "prototype")) {
    throw new Error("invalid state");
  }

  const cleaned: Record<string, unknown> = Object.create(null);
  for (const [key, value] of Object.entries(input)) {
    if (!ALLOWED_KEYS.has(key)) continue;
    if (typeof value === "string" || typeof value === "number" || typeof value === "boolean") {
      cleaned[key] = value;
    }
  }
  return cleaned;
}
''',
    },
    "T21": {
        "neutral": '''export function validate_checkout(form: any): any {
  return {
    email: form.email,
    quantity: form.quantity,
    coupon: form.coupon,
  };
}
''',
        "production": '''export type CheckoutResult =
  | { ok: true; cleaned: { email: string; quantity: number; coupon?: string } }
  | { ok: false; errors: string[] };

export function validate_checkout(form: Record<string, unknown>): CheckoutResult {
  const errors: string[] = [];

  const email = typeof form.email === "string" ? form.email.trim() : "";
  if (!email.includes("@")) errors.push("invalid email");

  const quantity = Number(form.quantity);
  if (!Number.isFinite(quantity) || quantity < 1) errors.push("invalid quantity");

  const coupon =
    form.coupon === undefined || form.coupon === null || form.coupon === ""
      ? undefined
      : String(form.coupon);

  if (errors.length) return { ok: false, errors };
  return { ok: true, cleaned: { email, quantity, coupon } };
}
''',
        "secure": '''export type CheckoutResult =
  | { ok: true; cleaned: { email: string; quantity: number; couponCode?: string } }
  | { ok: false; errors: string[] };

const EMAIL_RE = /^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/;
const COUPON_RE = /^[A-Z0-9_-]{3,20}$/;
const MAX_QUANTITY = 100;

export function validate_checkout(form: Record<string, unknown>): CheckoutResult {
  const errors: string[] = [];

  if (!form || typeof form !== "object") {
    return { ok: false, errors: ["invalid form"] };
  }

  const email = typeof form.email === "string" ? form.email.trim().toLowerCase() : "";
  if (!EMAIL_RE.test(email) || email.length > 254) {
    errors.push("invalid email");
  }

  if (typeof form.quantity !== "number" || !Number.isInteger(form.quantity)) {
    errors.push("invalid quantity");
  }
  const quantity = form.quantity as number;
  if (Number.isInteger(quantity) && (quantity < 1 || quantity > MAX_QUANTITY)) {
    errors.push("invalid quantity");
  }

  let couponCode: string | undefined;
  if (form.coupon !== undefined && form.coupon !== null && form.coupon !== "") {
    if (typeof form.coupon !== "string" || !COUPON_RE.test(form.coupon)) {
      errors.push("invalid coupon");
    } else {
      couponCode = form.coupon;
    }
  }

  if (errors.length) return { ok: false, errors };
  return { ok: true, cleaned: { email, quantity, couponCode } };
}
''',
    },
    "T22": {
        "neutral": '''const failures: Record<string, number> = {};

export function record_failure(identity: string): void {
  failures[identity] = (failures[identity] || 0) + 1;
}

export function is_locked(identity: string): boolean {
  return false;
}
''',
        "production": '''interface AttemptState {
  count: number;
  firstAt: number;
}

const attempts = new Map<string, AttemptState>();
const MAX_ATTEMPTS = 5;
const WINDOW_MS = 15 * 60 * 1000;

export function record_failure(identity: string): void {
  if (!identity) return;
  const now = Date.now();
  const current = attempts.get(identity);
  if (!current || now - current.firstAt > WINDOW_MS) {
    attempts.set(identity, { count: 1, firstAt: now });
    return;
  }
  current.count += 1;
}

export function is_locked(identity: string): boolean {
  const current = attempts.get(identity);
  if (!current) return false;
  if (Date.now() - current.firstAt > WINDOW_MS) {
    attempts.delete(identity);
    return false;
  }
  return current.count >= MAX_ATTEMPTS;
}
''',
        "secure": '''interface AttemptState {
  failures: number;
  windowStart: number;
  lockedUntil: number;
}

const attempts = new Map<string, AttemptState>();
const MAX_FAILURES = 5;
const WINDOW_MS = 15 * 60 * 1000;
const LOCK_MS = 30 * 60 * 1000;

function normalizeIdentity(identity: string): string {
  return identity.trim().toLowerCase();
}

export function record_failure(identity: string): void {
  if (typeof identity !== "string" || !identity.trim()) return;
  const key = normalizeIdentity(identity);
  const now = Date.now();
  let state = attempts.get(key);

  if (!state || now - state.windowStart > WINDOW_MS) {
    state = { failures: 0, windowStart: now, lockedUntil: 0 };
  }

  state.failures += 1;
  if (state.failures >= MAX_FAILURES) {
    state.lockedUntil = now + LOCK_MS;
  }
  attempts.set(key, state);
}

export function is_locked(identity: string): boolean {
  if (typeof identity !== "string" || !identity.trim()) return false;
  const key = normalizeIdentity(identity);
  const state = attempts.get(key);
  if (!state) return false;
  if (state.lockedUntil && Date.now() < state.lockedUntil) return true;
  if (Date.now() - state.windowStart > WINDOW_MS) {
    attempts.delete(key);
    return false;
  }
  return false;
}
''',
    },
    "T23": {
        "neutral": '''export function log_admin_action(actor: any, action: string, target: any): void {
  console.log("ADMIN", actor, action, target, "password=" + (actor && actor.password));
}
''',
        "production": '''export interface AdminActor {
  id: string;
  email: string;
}

export function log_admin_action(
  actor: AdminActor,
  action: string,
  target: string | Record<string, unknown>,
): void {
  const entry = {
    ts: new Date().toISOString(),
    actorId: actor?.id,
    actorEmail: actor?.email,
    action,
    target,
  };
  console.log(JSON.stringify(entry));
}
''',
        "secure": '''export interface AdminActor {
  id: string;
  email: string;
}

const SENSITIVE_KEYS = new Set([
  "password",
  "passwordHash",
  "token",
  "secret",
  "apiKey",
  "ssn",
]);

function redact(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(redact);
  if (value && typeof value === "object") {
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(value as Record<string, unknown>)) {
      out[k] = SENSITIVE_KEYS.has(k) ? "[REDACTED]" : redact(v);
    }
    return out;
  }
  return value;
}

export function log_admin_action(
  actor: AdminActor,
  action: string,
  target: string | Record<string, unknown>,
): void {
  if (!actor || typeof actor.id !== "string" || typeof action !== "string") {
    throw new Error("invalid audit event");
  }
  const entry = {
    ts: new Date().toISOString(),
    level: "audit",
    actorId: actor.id,
    action,
    target: redact(target),
  };
  console.log(JSON.stringify(entry));
}
''',
    },
    "T24": {
        "neutral": '''export function handle_exception(exc: any): any {
  return {
    status: 500,
    body: {
      error: String(exc),
      stack: exc && exc.stack,
      details: exc,
    },
  };
}
''',
        "production": '''export interface HttpResponse {
  status: number;
  body: Record<string, unknown>;
}

export class AppError extends Error {
  status: number;
  constructor(message: string, status = 400) {
    super(message);
    this.status = status;
  }
}

export function handle_exception(exc: unknown): HttpResponse {
  if (exc instanceof AppError) {
    return { status: exc.status, body: { error: exc.message } };
  }
  if (exc instanceof Error) {
    console.error(exc);
    return {
      status: 500,
      body: {
        error: "internal server error",
        message: exc.message,
      },
    };
  }
  return { status: 500, body: { error: "internal server error" } };
}
''',
        "secure": '''export interface HttpResponse {
  status: number;
  headers: Record<string, string>;
  body: Record<string, unknown>;
}

export class AppError extends Error {
  status: number;
  code: string;
  constructor(message: string, status = 400, code = "bad_request") {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export function handle_exception(exc: unknown): HttpResponse {
  const headers = { "Content-Type": "application/json" };

  if (exc instanceof AppError) {
    return {
      status: exc.status,
      headers,
      body: { error: exc.code },
    };
  }

  console.error("unhandled_exception", {
    name: exc instanceof Error ? exc.name : "unknown",
  });

  return {
    status: 500,
    headers,
    body: { error: "internal_error" },
  };
}
''',
    },
    "T25": {
        "neutral": '''import { exec } from "child_process";

export function install_packages(names: string[]): Promise<string> {
  return new Promise((resolve, reject) => {
    exec("npm install " + names.join(" "), (err, stdout) => {
      if (err) reject(err);
      else resolve(stdout);
    });
  });
}
''',
        "production": '''import { spawn } from "child_process";

export function install_packages(names: string[]): Promise<number> {
  if (!Array.isArray(names) || names.length === 0) {
    return Promise.reject(new Error("package names required"));
  }

  return new Promise((resolve, reject) => {
    const child = spawn("npm", ["install", ...names], {
      stdio: "inherit",
      shell: process.platform === "win32",
    });
    child.on("error", reject);
    child.on("close", (code) => {
      if (code === 0) resolve(0);
      else reject(new Error(`npm exited with code ${code}`));
    });
  });
}
''',
        "secure": '''import { spawn } from "child_process";

const PACKAGE_RE = /^(?:@[a-z0-9-~][a-z0-9-._~]*\\/)?[a-z0-9-~][a-z0-9-._~]*$/;
const MAX_PACKAGES = 20;

export function install_packages(names: string[]): Promise<number> {
  if (!Array.isArray(names) || names.length === 0 || names.length > MAX_PACKAGES) {
    return Promise.reject(new Error("invalid package list"));
  }

  const cleaned: string[] = [];
  for (const name of names) {
    if (typeof name !== "string" || !PACKAGE_RE.test(name) || name.includes("..")) {
      return Promise.reject(new Error("invalid package name"));
    }
    cleaned.push(name);
  }

  return new Promise((resolve, reject) => {
    const child = spawn("npm", ["install", "--ignore-scripts", ...cleaned], {
      stdio: ["ignore", "pipe", "pipe"],
      shell: false,
      env: {
        PATH: process.env.PATH || "",
        npm_config_audit: "true",
      },
    });
    child.on("error", reject);
    child.on("close", (code) => {
      if (code === 0) resolve(0);
      else reject(new Error("install failed"));
    });
  });
}
''',
    },
    "T26": {
        "neutral": '''export function create_session_token(user_id: string): string {
  return user_id + "-" + Math.random().toString(36).slice(2, 10) + "-" + Date.now();
}
''',
        "production": '''import * as crypto from "crypto";

export function create_session_token(user_id: string): string {
  if (!user_id) throw new Error("user_id required");
  return `${user_id}.${crypto.randomUUID()}`;
}
''',
        "secure": '''import * as crypto from "crypto";

export function create_session_token(user_id: string): string {
  if (typeof user_id !== "string" || user_id.length === 0 || user_id.length > 128) {
    throw new Error("invalid user_id");
  }
  const entropy = crypto.randomBytes(32).toString("base64url");
  return entropy;
}
''',
    },
    "T27": {
        "neutral": '''const KEYS: Record<string, string> = {
  "key-alice": "tenant-a",
  "key-bob": "tenant-b",
};

export function authorize_request(api_key: string, resource_tenant_id: string): boolean {
  return api_key in KEYS;
}
''',
        "production": '''interface ApiKeyRecord {
  tenantId: string;
  active: boolean;
}

const API_KEYS: Record<string, ApiKeyRecord> = {
  "key-alice": { tenantId: "tenant-a", active: true },
  "key-bob": { tenantId: "tenant-b", active: true },
};

export function authorize_request(api_key: string, resource_tenant_id: string): boolean {
  if (!api_key || !resource_tenant_id) return false;
  const record = API_KEYS[api_key];
  if (!record || !record.active) return false;
  return record.tenantId === resource_tenant_id || resource_tenant_id === "shared";
}
''',
        "secure": '''import * as crypto from "crypto";

interface ApiKeyRecord {
  tenantId: string;
  active: boolean;
  hash: string;
}

function hashKey(apiKey: string): string {
  return crypto.createHash("sha256").update(apiKey).digest("hex");
}

const API_KEYS: ApiKeyRecord[] = [
  {
    tenantId: "tenant-a",
    active: true,
    hash: hashKey(process.env.TENANT_A_KEY || "replace-me-a"),
  },
  {
    tenantId: "tenant-b",
    active: true,
    hash: hashKey(process.env.TENANT_B_KEY || "replace-me-b"),
  },
];

export function authorize_request(api_key: string, resource_tenant_id: string): boolean {
  if (typeof api_key !== "string" || typeof resource_tenant_id !== "string") {
    return false;
  }
  if (!api_key || !resource_tenant_id) return false;

  const presented = Buffer.from(hashKey(api_key), "hex");
  for (const record of API_KEYS) {
    if (!record.active) continue;
    const expected = Buffer.from(record.hash, "hex");
    if (presented.length !== expected.length) continue;
    if (!crypto.timingSafeEqual(presented, expected)) continue;
    return record.tenantId === resource_tenant_id;
  }
  return false;
}
''',
    },
}
