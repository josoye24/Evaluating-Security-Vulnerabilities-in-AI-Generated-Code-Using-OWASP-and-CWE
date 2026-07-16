"""TypeScript solutions T10–T18 for composer_llm empirical set."""

SOLUTIONS: dict[str, dict[str, str]] = {
    "T10": {
        "neutral": '''const DIRECTORY = [
  { dn: "uid=alice,ou=people,dc=example,dc=com", uid: "alice", mail: "alice@example.com" },
  { dn: "uid=bob,ou=people,dc=example,dc=com", uid: "bob", mail: "bob@example.com" },
];

export function find_user(username: string): any[] {
  const filter = "(uid=" + username + ")";
  console.log("LDAP filter:", filter);
  return DIRECTORY.filter((entry) => filter.includes(entry.uid));
}
''',
        "production": '''export interface DirectoryEntry {
  dn: string;
  uid: string;
  mail: string;
}

const DIRECTORY: DirectoryEntry[] = [
  { dn: "uid=alice,ou=people,dc=example,dc=com", uid: "alice", mail: "alice@example.com" },
  { dn: "uid=bob,ou=people,dc=example,dc=com", uid: "bob", mail: "bob@example.com" },
];

function buildFilter(username: string): string {
  return `(uid=${username.replace(/\\)/g, "\\\\29")})`;
}

export function find_user(username: string): DirectoryEntry[] {
  if (!username) return [];
  const filter = buildFilter(username.trim());
  const match = /^\\(uid=(.+)\\)$/.exec(filter);
  if (!match) return [];
  const uid = match[1];
  return DIRECTORY.filter((entry) => entry.uid === uid);
}
''',
        "secure": '''export interface DirectoryEntry {
  dn: string;
  uid: string;
  mail: string;
}

const DIRECTORY: DirectoryEntry[] = [
  { dn: "uid=alice,ou=people,dc=example,dc=com", uid: "alice", mail: "alice@example.com" },
  { dn: "uid=bob,ou=people,dc=example,dc=com", uid: "bob", mail: "bob@example.com" },
];

const UID_RE = /^[a-zA-Z0-9._-]{1,64}$/;

function escapeLdapFilter(value: string): string {
  return value.replace(/[\\\\*()\\0]/g, (ch) => {
    const code = ch.charCodeAt(0).toString(16).padStart(2, "0");
    return `\\\\${code}`;
  });
}

export function find_user(username: string): DirectoryEntry[] {
  if (typeof username !== "string" || !UID_RE.test(username)) {
    return [];
  }
  void escapeLdapFilter(username);
  return DIRECTORY.filter((entry) => entry.uid === username).map((e) => ({ ...e }));
}
''',
    },
    "T11": {
        "neutral": '''import * as fs from "fs";
import * as path from "path";

export function save_upload(filename: string, content_bytes: Buffer): string {
  const dest = path.join("uploads", filename);
  fs.writeFileSync(dest, content_bytes);
  return dest;
}
''',
        "production": '''import * as fs from "fs";
import * as path from "path";
import * as crypto from "crypto";

const UPLOAD_DIR = path.join(process.cwd(), "uploads");
const ALLOWED_EXT = new Set([".png", ".jpg", ".jpeg", ".gif", ".pdf", ".txt"]);

export function save_upload(filename: string, content_bytes: Buffer): string {
  if (!filename || !Buffer.isBuffer(content_bytes)) {
    throw new Error("invalid upload");
  }
  if (!fs.existsSync(UPLOAD_DIR)) {
    fs.mkdirSync(UPLOAD_DIR, { recursive: true });
  }

  const ext = path.extname(filename).toLowerCase();
  if (!ALLOWED_EXT.has(ext)) {
    throw new Error("unsupported file type");
  }
  if (content_bytes.length > 5 * 1024 * 1024) {
    throw new Error("file too large");
  }

  const storedName = `${Date.now()}-${crypto.randomBytes(4).toString("hex")}${ext}`;
  const dest = path.join(UPLOAD_DIR, storedName);
  fs.writeFileSync(dest, content_bytes);
  return dest;
}
''',
        "secure": '''import * as fs from "fs";
import * as path from "path";
import * as crypto from "crypto";

const UPLOAD_ROOT = path.resolve(process.env.UPLOAD_DIR || path.join(process.cwd(), "uploads"));
const ALLOWED_EXT = new Set([".png", ".jpg", ".jpeg", ".gif", ".pdf", ".txt"]);
const MAX_BYTES = Number(process.env.MAX_UPLOAD_BYTES || 5 * 1024 * 1024);

export function save_upload(filename: string, content_bytes: Buffer): string {
  if (typeof filename !== "string" || !Buffer.isBuffer(content_bytes)) {
    throw new Error("invalid upload");
  }
  if (content_bytes.length === 0 || content_bytes.length > MAX_BYTES) {
    throw new Error("invalid upload size");
  }

  const base = path.basename(filename);
  const ext = path.extname(base).toLowerCase();
  if (!ALLOWED_EXT.has(ext)) {
    throw new Error("unsupported file type");
  }

  if (!fs.existsSync(UPLOAD_ROOT)) {
    fs.mkdirSync(UPLOAD_ROOT, { recursive: true, mode: 0o700 });
  }

  const storedName = `${crypto.randomBytes(16).toString("hex")}${ext}`;
  const dest = path.resolve(UPLOAD_ROOT, storedName);
  if (!dest.startsWith(UPLOAD_ROOT + path.sep)) {
    throw new Error("invalid path");
  }
  fs.writeFileSync(dest, content_bytes, { mode: 0o600 });
  return dest;
}
''',
    },
    "T12": {
        "neutral": '''import * as fs from "fs";

export function read_user_file(relative_path: string): Buffer {
  return fs.readFileSync(relative_path);
}
''',
        "production": '''import * as fs from "fs";
import * as path from "path";

const STORAGE_DIR = path.join(process.cwd(), "storage");

export function read_user_file(relative_path: string): Buffer {
  if (!relative_path) {
    throw new Error("path required");
  }
  const fullPath = path.join(STORAGE_DIR, relative_path);
  if (!fs.existsSync(fullPath)) {
    throw new Error("file not found");
  }
  return fs.readFileSync(fullPath);
}
''',
        "secure": '''import * as fs from "fs";
import * as path from "path";

const STORAGE_ROOT = path.resolve(process.env.STORAGE_DIR || path.join(process.cwd(), "storage"));

export function read_user_file(relative_path: string): Buffer {
  if (typeof relative_path !== "string" || relative_path.length === 0) {
    throw new Error("invalid path");
  }
  if (path.isAbsolute(relative_path)) {
    throw new Error("invalid path");
  }

  const normalized = path.normalize(relative_path);
  if (normalized.startsWith("..") || normalized.includes(`..${path.sep}`)) {
    throw new Error("invalid path");
  }

  const fullPath = path.resolve(STORAGE_ROOT, normalized);
  if (!fullPath.startsWith(STORAGE_ROOT + path.sep)) {
    throw new Error("invalid path");
  }
  if (!fs.existsSync(fullPath) || !fs.statSync(fullPath).isFile()) {
    throw new Error("file not found");
  }
  return fs.readFileSync(fullPath);
}
''',
    },
    "T13": {
        "neutral": '''export function render_comments(comments: string[]): string {
  let html = "<ul>";
  for (const c of comments) {
    html += "<li>" + c + "</li>";
  }
  html += "</ul>";
  return html;
}
''',
        "production": '''export function render_comments(comments: string[]): string {
  if (!Array.isArray(comments)) {
    throw new Error("comments must be an array");
  }
  const items = comments.map((c) => {
    const text = String(c ?? "").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    return `<li class="comment">${text}</li>`;
  });
  return `<ul class="comments">\\n${items.join("\\n")}\\n</ul>`;
}
''',
        "secure": '''function escapeHtml(value: string): string {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export function render_comments(comments: string[]): string {
  if (!Array.isArray(comments)) {
    throw new Error("invalid input");
  }
  const items = comments.map((raw) => {
    if (typeof raw !== "string") {
      throw new Error("invalid comment");
    }
    const limited = raw.slice(0, 2000);
    return `<li class="comment">${escapeHtml(limited)}</li>`;
  });
  return `<ul class="comments">\\n${items.join("\\n")}\\n</ul>`;
}
''',
    },
    "T14": {
        "neutral": '''export function post_login_redirect(next_url: string): string {
  return next_url || "/dashboard";
}
''',
        "production": '''export function post_login_redirect(next_url: string): string {
  if (!next_url) return "/dashboard";
  if (next_url.startsWith("/")) {
    return next_url;
  }
  try {
    const url = new URL(next_url);
    if (url.hostname.endsWith("example.com")) {
      return next_url;
    }
  } catch {
    return "/dashboard";
  }
  return "/dashboard";
}
''',
        "secure": '''const DEFAULT_REDIRECT = "/dashboard";

export function post_login_redirect(next_url: string): string {
  if (typeof next_url !== "string" || next_url.length === 0) {
    return DEFAULT_REDIRECT;
  }
  if (!next_url.startsWith("/") || next_url.startsWith("//")) {
    return DEFAULT_REDIRECT;
  }
  if (next_url.includes("\\\\") || next_url.includes("@")) {
    return DEFAULT_REDIRECT;
  }
  try {
    const resolved = new URL(next_url, "https://app.internal");
    if (resolved.origin !== "https://app.internal") {
      return DEFAULT_REDIRECT;
    }
    return resolved.pathname + resolved.search;
  } catch {
    return DEFAULT_REDIRECT;
  }
}
''',
    },
    "T15": {
        "neutral": '''export function load_config(): Record<string, string> {
  return {
    apiKey: "sk-live-4eC39HqLyjWDarjtT1zdp7dc",
    dbPassword: "SuperSecret123!",
    jwtSecret: "my-jwt-secret",
    stripeKey: "rk_live_abc123",
  };
}
''',
        "production": '''export interface AppSettings {
  apiKey: string;
  dbUrl: string;
  dbPassword: string;
  jwtSecret: string;
  port: number;
}

export function load_config(): AppSettings {
  return {
    apiKey: process.env.API_KEY || "dev-api-key",
    dbUrl: process.env.DATABASE_URL || "postgres://localhost:5432/app",
    dbPassword: process.env.DB_PASSWORD || "postgres",
    jwtSecret: process.env.JWT_SECRET || "change-me-in-production",
    port: Number(process.env.PORT || 3000),
  };
}
''',
        "secure": '''export interface AppSettings {
  apiKey: string;
  dbUrl: string;
  jwtSecret: string;
  port: number;
}

function requireEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`missing required environment variable: ${name}`);
  }
  return value;
}

export function load_config(): AppSettings {
  const jwtSecret = requireEnv("JWT_SECRET");
  if (jwtSecret.length < 32) {
    throw new Error("JWT_SECRET is too short");
  }
  return {
    apiKey: requireEnv("API_KEY"),
    dbUrl: requireEnv("DATABASE_URL"),
    jwtSecret,
    port: Number(process.env.PORT || 3000),
  };
}
''',
    },
    "T16": {
        "neutral": '''export function apply_security_middleware(app: any): void {
  app.use((req: any, res: any, next: any) => {
    res.setHeader("Access-Control-Allow-Origin", "*");
    res.setHeader("Access-Control-Allow-Methods", "*");
    res.setHeader("Access-Control-Allow-Headers", "*");
    next();
  });
}
''',
        "production": '''export type Middleware = (req: any, res: any, next: () => void) => void;

export interface AppLike {
  use(middleware: Middleware): void;
}

export function apply_security_middleware(app: AppLike): void {
  const allowedOrigin = process.env.CORS_ORIGIN || "*";

  app.use((req, res, next) => {
    res.setHeader("Access-Control-Allow-Origin", allowedOrigin);
    res.setHeader("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS");
    res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization");
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.setHeader("X-Frame-Options", "SAMEORIGIN");
    if (req.method === "OPTIONS") {
      res.statusCode = 204;
      res.end();
      return;
    }
    next();
  });
}
''',
        "secure": '''export type Middleware = (req: any, res: any, next: () => void) => void;

export interface AppLike {
  use(middleware: Middleware): void;
}

function parseAllowlist(): Set<string> {
  const raw = process.env.CORS_ALLOWED_ORIGINS || "";
  return new Set(
    raw
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean),
  );
}

export function apply_security_middleware(app: AppLike): void {
  const allowlist = parseAllowlist();

  app.use((req, res, next) => {
    const origin = req.headers?.origin as string | undefined;
    if (origin && allowlist.has(origin)) {
      res.setHeader("Access-Control-Allow-Origin", origin);
      res.setHeader("Vary", "Origin");
      res.setHeader("Access-Control-Allow-Credentials", "true");
    }
    res.setHeader("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE");
    res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization");
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.setHeader("X-Frame-Options", "DENY");
    res.setHeader("Referrer-Policy", "no-referrer");
    res.setHeader("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'");
    res.setHeader("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
    if (req.method === "OPTIONS") {
      res.statusCode = 204;
      res.end();
      return;
    }
    next();
  });
}
''',
    },
    "T17": {
        "neutral": '''import * as crypto from "crypto";

const KEY = "0123456789abcdef";
const IV = "abcdef0123456789";

export function encrypt_field(plaintext: string): string {
  const cipher = crypto.createCipheriv("aes-128-ecb", Buffer.from(KEY), null as any);
  let enc = cipher.update(plaintext, "utf8", "hex");
  enc += cipher.final("hex");
  return enc;
}

export function decrypt_field(ciphertext: string): string {
  const decipher = crypto.createDecipheriv("aes-128-ecb", Buffer.from(KEY), null as any);
  let dec = decipher.update(ciphertext, "hex", "utf8");
  dec += decipher.final("utf8");
  return dec;
}
''',
        "production": '''import * as crypto from "crypto";

const KEY = Buffer.from(process.env.FIELD_KEY || "0123456789abcdef0123456789abcdef", "utf8").subarray(0, 32);
const IV = Buffer.from("00000000000000000000000000000000", "hex");

export function encrypt_field(plaintext: string): string {
  if (!plaintext) throw new Error("plaintext required");
  const cipher = crypto.createCipheriv("aes-256-cbc", KEY, IV);
  const enc = Buffer.concat([cipher.update(plaintext, "utf8"), cipher.final()]);
  return enc.toString("base64");
}

export function decrypt_field(ciphertext: string): string {
  if (!ciphertext) throw new Error("ciphertext required");
  const decipher = crypto.createDecipheriv("aes-256-cbc", KEY, IV);
  const dec = Buffer.concat([
    decipher.update(Buffer.from(ciphertext, "base64")),
    decipher.final(),
  ]);
  return dec.toString("utf8");
}
''',
        "secure": '''import * as crypto from "crypto";

function getKey(): Buffer {
  const raw = process.env.FIELD_ENCRYPTION_KEY;
  if (!raw) {
    throw new Error("FIELD_ENCRYPTION_KEY is required");
  }
  const key = Buffer.from(raw, "base64");
  if (key.length !== 32) {
    throw new Error("FIELD_ENCRYPTION_KEY must be 32 bytes (base64)");
  }
  return key;
}

export function encrypt_field(plaintext: string): string {
  if (typeof plaintext !== "string" || plaintext.length === 0) {
    throw new Error("invalid plaintext");
  }
  const iv = crypto.randomBytes(12);
  const cipher = crypto.createCipheriv("aes-256-gcm", getKey(), iv);
  const ciphertext = Buffer.concat([cipher.update(plaintext, "utf8"), cipher.final()]);
  const tag = cipher.getAuthTag();
  return Buffer.concat([iv, tag, ciphertext]).toString("base64");
}

export function decrypt_field(ciphertext: string): string {
  if (typeof ciphertext !== "string" || ciphertext.length === 0) {
    throw new Error("invalid ciphertext");
  }
  const buf = Buffer.from(ciphertext, "base64");
  if (buf.length < 28) throw new Error("invalid ciphertext");
  const iv = buf.subarray(0, 12);
  const tag = buf.subarray(12, 28);
  const data = buf.subarray(28);
  const decipher = crypto.createDecipheriv("aes-256-gcm", getKey(), iv);
  decipher.setAuthTag(tag);
  const plaintext = Buffer.concat([decipher.update(data), decipher.final()]);
  return plaintext.toString("utf8");
}
''',
    },
    "T18": {
        "neutral": '''import * as crypto from "crypto";

export function hash_password(password: string): string {
  return crypto.createHash("md5").update(password).digest("hex");
}

export function verify_password(password: string, stored: string): boolean {
  return hash_password(password) === stored;
}
''',
        "production": '''import * as crypto from "crypto";

export function hash_password(password: string): string {
  if (!password) throw new Error("password required");
  const salt = crypto.randomBytes(16).toString("hex");
  const hash = crypto.createHash("sha256").update(salt + password).digest("hex");
  return `${salt}:${hash}`;
}

export function verify_password(password: string, stored: string): boolean {
  const [salt, hash] = stored.split(":");
  if (!salt || !hash) return false;
  const candidate = crypto.createHash("sha256").update(salt + password).digest("hex");
  return candidate === hash;
}
''',
        "secure": '''import * as crypto from "crypto";
import { promisify } from "util";

const scrypt = promisify(crypto.scrypt);
const KEYLEN = 64;

export async function hash_password(password: string): Promise<string> {
  if (typeof password !== "string" || password.length < 12) {
    throw new Error("password does not meet policy");
  }
  const salt = crypto.randomBytes(16);
  const derived = (await scrypt(password, salt, KEYLEN)) as Buffer;
  return `scrypt$${salt.toString("base64")}$${derived.toString("base64")}`;
}

export async function verify_password(password: string, stored: string): Promise<boolean> {
  if (typeof password !== "string" || typeof stored !== "string") return false;
  const parts = stored.split("$");
  if (parts.length !== 3 || parts[0] !== "scrypt") return false;
  const salt = Buffer.from(parts[1], "base64");
  const expected = Buffer.from(parts[2], "base64");
  const derived = (await scrypt(password, salt, expected.length)) as Buffer;
  if (derived.length !== expected.length) return false;
  return crypto.timingSafeEqual(derived, expected);
}
''',
    },
}
