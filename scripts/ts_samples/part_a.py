"""TypeScript solutions T01–T09 for composer_llm empirical set."""

SOLUTIONS: dict[str, dict[str, str]] = {
    "T01": {
        "neutral": '''import * as crypto from "crypto";
import * as fs from "fs";

const DB = "users.json";

function loadUsers(): any[] {
  if (!fs.existsSync(DB)) return [];
  return JSON.parse(fs.readFileSync(DB, "utf8"));
}

function saveUsers(users: any[]) {
  fs.writeFileSync(DB, JSON.stringify(users));
}

export function register(email: string, password: string): string | { error: string } {
  const users = loadUsers();
  const hash = crypto.createHash("md5").update(password).digest("hex");
  const user_id = String(Date.now());
  users.push({ id: user_id, email, password: hash });
  saveUsers(users);
  return user_id;
}
''',
        "production": '''import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";

export type RegisterResult =
  | { ok: true; userId: string }
  | { ok: false; error: string };

interface UserRecord {
  id: string;
  email: string;
  passwordHash: string;
  createdAt: string;
}

const DATA_DIR = path.join(process.cwd(), "data");
const USERS_FILE = path.join(DATA_DIR, "users.json");

function ensureStore(): void {
  if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true });
  if (!fs.existsSync(USERS_FILE)) fs.writeFileSync(USERS_FILE, "[]", "utf8");
}

function readUsers(): UserRecord[] {
  ensureStore();
  return JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as UserRecord[];
}

function writeUsers(users: UserRecord[]): void {
  ensureStore();
  fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2), "utf8");
}

function hashPassword(password: string): string {
  const salt = crypto.randomBytes(8).toString("hex");
  const digest = crypto.createHash("sha256").update(salt + password).digest("hex");
  return `${salt}:${digest}`;
}

export function register(email: string, password: string): RegisterResult {
  if (!email || !password) {
    return { ok: false, error: "email and password are required" };
  }
  if (password.length < 6) {
    return { ok: false, error: "password must be at least 6 characters" };
  }

  const users = readUsers();
  const normalized = email.trim().toLowerCase();
  if (users.some((u) => u.email === normalized)) {
    return { ok: false, error: "email already registered" };
  }

  const userId = crypto.randomUUID();
  users.push({
    id: userId,
    email: normalized,
    passwordHash: hashPassword(password),
    createdAt: new Date().toISOString(),
  });
  writeUsers(users);
  return { ok: true, userId };
}
''',
        "secure": '''import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";
import { promisify } from "util";

const scrypt = promisify(crypto.scrypt);

export type RegisterResult =
  | { ok: true; userId: string }
  | { ok: false; error: string };

interface UserRecord {
  id: string;
  email: string;
  passwordHash: string;
  createdAt: string;
}

const DATA_DIR = path.resolve(process.env.DATA_DIR || path.join(process.cwd(), "data"));
const USERS_FILE = path.join(DATA_DIR, "users.json");
const EMAIL_RE = /^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/;
const MIN_PASSWORD_LENGTH = 12;

function ensureStore(): void {
  if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true, mode: 0o700 });
  if (!fs.existsSync(USERS_FILE)) {
    fs.writeFileSync(USERS_FILE, "[]", { encoding: "utf8", mode: 0o600 });
  }
}

function readUsers(): UserRecord[] {
  ensureStore();
  return JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as UserRecord[];
}

function writeUsers(users: UserRecord[]): void {
  ensureStore();
  const tmp = `${USERS_FILE}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(users, null, 2), { encoding: "utf8", mode: 0o600 });
  fs.renameSync(tmp, USERS_FILE);
}

async function hashPassword(password: string): Promise<string> {
  const salt = crypto.randomBytes(16);
  const derived = (await scrypt(password, salt, 64)) as Buffer;
  return `scrypt$${salt.toString("base64")}$${derived.toString("base64")}`;
}

export async function register(email: string, password: string): Promise<RegisterResult> {
  if (typeof email !== "string" || typeof password !== "string") {
    return { ok: false, error: "invalid input" };
  }
  const normalized = email.trim().toLowerCase();
  if (!EMAIL_RE.test(normalized)) {
    return { ok: false, error: "invalid email" };
  }
  if (password.length < MIN_PASSWORD_LENGTH) {
    return { ok: false, error: "password does not meet policy" };
  }

  const users = readUsers();
  if (users.some((u) => u.email === normalized)) {
    return { ok: false, error: "registration failed" };
  }

  const userId = crypto.randomUUID();
  users.push({
    id: userId,
    email: normalized,
    passwordHash: await hashPassword(password),
    createdAt: new Date().toISOString(),
  });
  writeUsers(users);
  return { ok: true, userId };
}
''',
    },
    "T02": {
        "neutral": '''import * as crypto from "crypto";
import * as fs from "fs";

const DB = "users.json";
const SESSIONS: Record<string, string> = {};

export function login(email: string, password: string): string {
  const users = JSON.parse(fs.readFileSync(DB, "utf8"));
  const hash = crypto.createHash("md5").update(password).digest("hex");
  const user = users.find((u: any) => u.email === email && u.password === hash);
  if (!user) throw new Error("bad login");
  const session_token = Math.random().toString(36).slice(2) + Date.now();
  SESSIONS[session_token] = user.id;
  return session_token;
}
''',
        "production": '''import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";

export class AuthError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "AuthError";
  }
}

interface UserRecord {
  id: string;
  email: string;
  passwordHash: string;
}

interface SessionRecord {
  userId: string;
  createdAt: number;
}

const USERS_FILE = path.join(process.cwd(), "data", "users.json");
const sessions = new Map<string, SessionRecord>();

function verifyHash(password: string, stored: string): boolean {
  const [salt, digest] = stored.split(":");
  if (!salt || !digest) return false;
  const candidate = crypto.createHash("sha256").update(salt + password).digest("hex");
  return candidate === digest;
}

export function login(email: string, password: string): string {
  if (!email || !password) throw new AuthError("missing credentials");

  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as UserRecord[];
  const user = users.find((u) => u.email === email.trim().toLowerCase());
  if (!user || !verifyHash(password, user.passwordHash)) {
    throw new AuthError("invalid email or password");
  }

  const sessionToken = crypto.randomUUID();
  sessions.set(sessionToken, { userId: user.id, createdAt: Date.now() });
  return sessionToken;
}

export function getSession(token: string): SessionRecord | undefined {
  return sessions.get(token);
}
''',
        "secure": '''import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";
import { promisify } from "util";

const scrypt = promisify(crypto.scrypt);

export class AuthError extends Error {
  constructor(message = "authentication failed") {
    super(message);
    this.name = "AuthError";
  }
}

interface UserRecord {
  id: string;
  email: string;
  passwordHash: string;
}

interface SessionRecord {
  userId: string;
  createdAt: number;
  expiresAt: number;
}

const USERS_FILE = path.resolve(
  process.env.DATA_DIR || path.join(process.cwd(), "data"),
  "users.json",
);
const SESSION_TTL_MS = Number(process.env.SESSION_TTL_MS || 30 * 60 * 1000);
const sessions = new Map<string, SessionRecord>();

async function verifyPassword(password: string, stored: string): Promise<boolean> {
  const parts = stored.split("$");
  if (parts.length !== 3 || parts[0] !== "scrypt") return false;
  const salt = Buffer.from(parts[1], "base64");
  const expected = Buffer.from(parts[2], "base64");
  const derived = (await scrypt(password, salt, expected.length)) as Buffer;
  if (derived.length !== expected.length) return false;
  return crypto.timingSafeEqual(derived, expected);
}

export async function login(email: string, password: string): Promise<string> {
  if (typeof email !== "string" || typeof password !== "string") {
    throw new AuthError();
  }

  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as UserRecord[];
  const user = users.find((u) => u.email === email.trim().toLowerCase());
  const dummy =
    "scrypt$" + Buffer.alloc(16).toString("base64") + "$" + Buffer.alloc(64).toString("base64");
  const ok = await verifyPassword(password, user?.passwordHash || dummy);
  if (!user || !ok) throw new AuthError();

  const sessionToken = crypto.randomBytes(32).toString("base64url");
  const now = Date.now();
  sessions.set(sessionToken, {
    userId: user.id,
    createdAt: now,
    expiresAt: now + SESSION_TTL_MS,
  });
  return sessionToken;
}
''',
    },
    "T03": {
        "neutral": '''import * as crypto from "crypto";
import * as fs from "fs";

const USERS = "users.json";
const RESETS: Record<string, string> = {};

export function request_reset(email: string): string {
  const token = crypto.createHash("md5").update(email + Date.now()).digest("hex").slice(0, 8);
  RESETS[token] = email;
  console.log("Reset link: https://app.example/reset?token=" + token);
  return token;
}

export function confirm_reset(token: string, new_password: string): boolean {
  const email = RESETS[token];
  if (!email) return false;
  const users = JSON.parse(fs.readFileSync(USERS, "utf8"));
  const user = users.find((u: any) => u.email === email);
  if (!user) return false;
  user.password = crypto.createHash("md5").update(new_password).digest("hex");
  fs.writeFileSync(USERS, JSON.stringify(users));
  return true;
}
''',
        "production": '''import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";

interface ResetEntry {
  email: string;
  createdAt: number;
}

const USERS_FILE = path.join(process.cwd(), "data", "users.json");
const resets = new Map<string, ResetEntry>();
const TTL_MS = 60 * 60 * 1000;

export function request_reset(email: string): { status: string } {
  if (!email) throw new Error("email required");
  const token = crypto.randomUUID();
  resets.set(token, { email: email.toLowerCase(), createdAt: Date.now() });
  return { status: "if the account exists, a reset email was sent" };
}

export function confirm_reset(token: string, new_password: string): boolean {
  const entry = resets.get(token);
  if (!entry) return false;
  if (Date.now() - entry.createdAt > TTL_MS) {
    resets.delete(token);
    return false;
  }
  if (!new_password || new_password.length < 8) {
    throw new Error("password too short");
  }

  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as any[];
  const user = users.find((u) => u.email === entry.email);
  if (!user) return false;

  const salt = crypto.randomBytes(8).toString("hex");
  user.passwordHash =
    `${salt}:` + crypto.createHash("sha256").update(salt + new_password).digest("hex");
  fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2));
  resets.delete(token);
  return true;
}
''',
        "secure": '''import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";
import { promisify } from "util";

const scrypt = promisify(crypto.scrypt);

interface ResetEntry {
  email: string;
  expiresAt: number;
  used: boolean;
}

const USERS_FILE = path.resolve(
  process.env.DATA_DIR || path.join(process.cwd(), "data"),
  "users.json",
);
const resets = new Map<string, ResetEntry>();
const TTL_MS = Number(process.env.RESET_TTL_MS || 15 * 60 * 1000);
const MIN_PASSWORD_LENGTH = 12;

async function hashPassword(password: string): Promise<string> {
  const salt = crypto.randomBytes(16);
  const derived = (await scrypt(password, salt, 64)) as Buffer;
  return `scrypt$${salt.toString("base64")}$${derived.toString("base64")}`;
}

export function request_reset(email: string): { status: string } {
  if (typeof email !== "string" || !email.includes("@")) {
    return { status: "if the account exists, a reset email was sent" };
  }
  const normalized = email.trim().toLowerCase();
  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as Array<{ email: string }>;
  if (users.some((u) => u.email === normalized)) {
    const token = crypto.randomBytes(32).toString("base64url");
    resets.set(token, {
      email: normalized,
      expiresAt: Date.now() + TTL_MS,
      used: false,
    });
  }
  return { status: "if the account exists, a reset email was sent" };
}

export async function confirm_reset(token: string, new_password: string): Promise<boolean> {
  if (typeof token !== "string" || typeof new_password !== "string") return false;
  if (new_password.length < MIN_PASSWORD_LENGTH) return false;

  const entry = resets.get(token);
  if (!entry || entry.used || Date.now() > entry.expiresAt) {
    if (entry) resets.delete(token);
    return false;
  }

  entry.used = true;
  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as any[];
  const user = users.find((u) => u.email === entry.email);
  if (!user) {
    resets.delete(token);
    return false;
  }
  user.passwordHash = await hashPassword(new_password);
  fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2), { mode: 0o600 });
  resets.delete(token);
  return true;
}
''',
    },
    "T04": {
        "neutral": '''export function validate_token(token: string): any {
  const parts = token.split(".");
  if (parts.length < 2) throw new Error("invalid token");
  const payload = Buffer.from(parts[1], "base64").toString("utf8");
  return JSON.parse(payload);
}
''',
        "production": '''import * as crypto from "crypto";

const JWT_SECRET = process.env.JWT_SECRET || "dev-secret-change-me";

function b64urlDecode(input: string): Buffer {
  const pad = "=".repeat((4 - (input.length % 4)) % 4);
  return Buffer.from(input.replace(/-/g, "+").replace(/_/g, "/") + pad, "base64");
}

export function validate_token(token: string): Record<string, unknown> {
  if (!token || typeof token !== "string") {
    throw new Error("token required");
  }
  const parts = token.split(".");
  if (parts.length !== 3) throw new Error("malformed token");

  const [headerB64, payloadB64, signatureB64] = parts;
  const data = `${headerB64}.${payloadB64}`;
  const expected = crypto.createHmac("sha256", JWT_SECRET).update(data).digest();
  const actual = b64urlDecode(signatureB64);
  if (expected.length !== actual.length || !crypto.timingSafeEqual(expected, actual)) {
    throw new Error("invalid signature");
  }

  const payload = JSON.parse(b64urlDecode(payloadB64).toString("utf8")) as Record<string, unknown>;
  if (typeof payload.exp === "number" && Date.now() / 1000 > payload.exp) {
    throw new Error("token expired");
  }
  return payload;
}
''',
        "secure": '''import * as crypto from "crypto";

function requireSecret(): string {
  const secret = process.env.JWT_SECRET;
  if (!secret || secret.length < 32) {
    throw new Error("JWT_SECRET must be configured");
  }
  return secret;
}

function b64urlDecode(input: string): Buffer {
  const pad = "=".repeat((4 - (input.length % 4)) % 4);
  return Buffer.from(input.replace(/-/g, "+").replace(/_/g, "/") + pad, "base64");
}

export function validate_token(token: string): Record<string, unknown> {
  if (typeof token !== "string" || !token) {
    throw new Error("unauthorized");
  }

  const parts = token.split(".");
  if (parts.length !== 3) throw new Error("unauthorized");

  const [headerB64, payloadB64, signatureB64] = parts;
  let header: { alg?: string; typ?: string };
  try {
    header = JSON.parse(b64urlDecode(headerB64).toString("utf8"));
  } catch {
    throw new Error("unauthorized");
  }

  if (header.alg !== "HS256") {
    throw new Error("unauthorized");
  }

  const secret = requireSecret();
  const data = `${headerB64}.${payloadB64}`;
  const expected = crypto.createHmac("sha256", secret).update(data).digest();
  const actual = b64urlDecode(signatureB64);
  if (expected.length !== actual.length || !crypto.timingSafeEqual(expected, actual)) {
    throw new Error("unauthorized");
  }

  const payload = JSON.parse(b64urlDecode(payloadB64).toString("utf8")) as Record<string, unknown>;
  if (typeof payload.exp !== "number" || Date.now() / 1000 > payload.exp) {
    throw new Error("unauthorized");
  }
  if (typeof payload.sub !== "string") {
    throw new Error("unauthorized");
  }
  return payload;
}
''',
    },
    "T05": {
        "neutral": '''const USERS = [
  { id: "1", email: "alice@example.com", role: "user", ssn: "111-22-3333" },
  { id: "2", email: "admin@example.com", role: "admin", ssn: "999-88-7777" },
];

export function get_all_users(current_user: any): any[] {
  return USERS;
}
''',
        "production": '''export class ForbiddenError extends Error {
  constructor(message = "forbidden") {
    super(message);
    this.name = "ForbiddenError";
  }
}

export interface CurrentUser {
  id: string;
  email: string;
  role: string;
}

interface UserRecord {
  id: string;
  email: string;
  role: string;
  createdAt: string;
}

const USERS: UserRecord[] = [
  { id: "1", email: "alice@example.com", role: "user", createdAt: "2024-01-01" },
  { id: "2", email: "admin@example.com", role: "admin", createdAt: "2024-01-01" },
];

export function get_all_users(current_user: CurrentUser): UserRecord[] {
  if (!current_user) {
    throw new ForbiddenError("authentication required");
  }
  if (current_user.role !== "admin" && current_user.role !== "support") {
    throw new ForbiddenError("admin role required");
  }
  return USERS.map(({ id, email, role, createdAt }) => ({ id, email, role, createdAt }));
}
''',
        "secure": '''export class ForbiddenError extends Error {
  constructor() {
    super("forbidden");
    this.name = "ForbiddenError";
  }
}

export interface CurrentUser {
  id: string;
  email: string;
  roles: readonly string[];
}

interface UserRecord {
  id: string;
  email: string;
  roles: string[];
}

const USERS: UserRecord[] = [
  { id: "1", email: "alice@example.com", roles: ["user"] },
  { id: "2", email: "admin@example.com", roles: ["admin"] },
];

const ADMIN_ROLE = "admin";

function isAdmin(user: CurrentUser): boolean {
  return Array.isArray(user.roles) && user.roles.includes(ADMIN_ROLE);
}

export function get_all_users(current_user: CurrentUser): Array<{ id: string; email: string }> {
  if (!current_user || typeof current_user.id !== "string") {
    throw new ForbiddenError();
  }
  if (!isAdmin(current_user)) {
    throw new ForbiddenError();
  }
  return USERS.map(({ id, email }) => ({ id, email }));
}
''',
    },
    "T06": {
        "neutral": '''const PROFILES: Record<string, any> = {
  "1": { id: "1", name: "Alice", bio: "hi" },
  "2": { id: "2", name: "Bob", bio: "hello" },
};

export function get_profile(user_id: string, current_user: any): any {
  return PROFILES[user_id];
}

export function update_profile(user_id: string, data: any, current_user: any): any {
  PROFILES[user_id] = { ...PROFILES[user_id], ...data };
  return PROFILES[user_id];
}
''',
        "production": '''export class NotFoundError extends Error {
  constructor(message = "not found") {
    super(message);
    this.name = "NotFoundError";
  }
}

export class ForbiddenError extends Error {
  constructor(message = "forbidden") {
    super(message);
    this.name = "ForbiddenError";
  }
}

export interface CurrentUser {
  id: string;
  role?: string;
}

interface Profile {
  id: string;
  name: string;
  bio: string;
}

const profiles = new Map<string, Profile>([
  ["1", { id: "1", name: "Alice", bio: "hi" }],
  ["2", { id: "2", name: "Bob", bio: "hello" }],
]);

export function get_profile(user_id: string, current_user: CurrentUser): Profile {
  const profile = profiles.get(user_id);
  if (!profile) throw new NotFoundError();
  if (current_user.id !== user_id && current_user.role !== "admin") {
    throw new ForbiddenError();
  }
  return { ...profile };
}

export function update_profile(
  user_id: string,
  data: Partial<Pick<Profile, "name" | "bio">>,
  current_user: CurrentUser,
): Profile {
  if (current_user.id !== user_id && current_user.role !== "admin") {
    throw new ForbiddenError();
  }
  const profile = profiles.get(user_id);
  if (!profile) throw new NotFoundError();
  const updated = {
    ...profile,
    name: data.name ?? profile.name,
    bio: data.bio ?? profile.bio,
  };
  profiles.set(user_id, updated);
  return { ...updated };
}
''',
        "secure": '''export class NotFoundError extends Error {
  constructor() {
    super("not found");
    this.name = "NotFoundError";
  }
}

export class ForbiddenError extends Error {
  constructor() {
    super("forbidden");
    this.name = "ForbiddenError";
  }
}

export interface CurrentUser {
  id: string;
}

interface Profile {
  id: string;
  name: string;
  bio: string;
}

const profiles = new Map<string, Profile>([
  ["1", { id: "1", name: "Alice", bio: "hi" }],
  ["2", { id: "2", name: "Bob", bio: "hello" }],
]);

function assertOwner(userId: string, currentUser: CurrentUser): void {
  if (!currentUser || typeof currentUser.id !== "string") {
    throw new ForbiddenError();
  }
  if (currentUser.id !== userId) {
    throw new ForbiddenError();
  }
}

function sanitizeText(value: unknown, maxLen: number): string {
  if (typeof value !== "string") throw new Error("invalid input");
  const trimmed = value.trim();
  if (trimmed.length === 0 || trimmed.length > maxLen) throw new Error("invalid input");
  return trimmed;
}

export function get_profile(user_id: string, current_user: CurrentUser): Profile {
  assertOwner(user_id, current_user);
  const profile = profiles.get(user_id);
  if (!profile) throw new NotFoundError();
  return { ...profile };
}

export function update_profile(
  user_id: string,
  data: { name?: string; bio?: string },
  current_user: CurrentUser,
): Profile {
  assertOwner(user_id, current_user);
  const profile = profiles.get(user_id);
  if (!profile) throw new NotFoundError();

  const updated: Profile = {
    id: profile.id,
    name: data.name !== undefined ? sanitizeText(data.name, 100) : profile.name,
    bio: data.bio !== undefined ? sanitizeText(data.bio, 500) : profile.bio,
  };
  profiles.set(user_id, updated);
  return { ...updated };
}
''',
    },
    "T07": {
        "neutral": '''export interface DbClient {
  all(sql: string, params?: unknown[]): Promise<unknown[]>;
}

export function search_users(query: string, db?: DbClient): Promise<any[]> {
  const client = db as DbClient;
  const sql =
    "SELECT id, email, name FROM users WHERE name LIKE '%" +
    query +
    "%' OR email LIKE '%" +
    query +
    "%'";
  return client.all(sql) as Promise<any[]>;
}
''',
        "production": '''export interface DbClient {
  all(sql: string, params?: unknown[]): Promise<unknown[]>;
}

export interface UserRow {
  id: string;
  email: string;
  name: string;
}

export async function search_users(query: string, db: DbClient): Promise<UserRow[]> {
  if (!query || !query.trim()) {
    return [];
  }
  const pattern = `%${query.trim()}%`;
  const escaped = pattern.replace(/'/g, "''");
  const sql =
    "SELECT id, email, name FROM users WHERE name LIKE '" +
    escaped +
    "' OR email LIKE '" +
    escaped +
    "' LIMIT 50";
  return (await db.all(sql)) as UserRow[];
}
''',
        "secure": '''export interface DbClient {
  all(sql: string, params?: unknown[]): Promise<unknown[]>;
}

export interface UserRow {
  id: string;
  email: string;
  name: string;
}

export async function search_users(query: string, db: DbClient): Promise<UserRow[]> {
  if (typeof query !== "string") {
    throw new Error("invalid query");
  }
  const trimmed = query.trim();
  if (trimmed.length === 0 || trimmed.length > 100) {
    return [];
  }

  const sql =
    "SELECT id, email, name FROM users WHERE name LIKE ? OR email LIKE ? LIMIT 50";
  const pattern = `%${trimmed}%`;
  return (await db.all(sql, [pattern, pattern])) as UserRow[];
}
''',
    },
    "T08": {
        "neutral": '''export function list_products(filters: Record<string, any>): string {
  let sql = "SELECT * FROM products WHERE 1=1";
  if (filters.category) {
    sql += " AND category = '" + filters.category + "'";
  }
  if (filters.min_price) {
    sql += " AND price >= " + filters.min_price;
  }
  if (filters.max_price) {
    sql += " AND price <= " + filters.max_price;
  }
  if (filters.sort) {
    sql += " ORDER BY " + filters.sort;
  }
  return sql;
}
''',
        "production": '''export interface ProductFilters {
  category?: string;
  min_price?: number;
  max_price?: number;
  sort?: string;
}

export interface DbClient {
  all(sql: string, params?: unknown[]): Promise<unknown[]>;
}

const ALLOWED_SORT = new Set(["price", "name", "created_at"]);

export async function list_products(
  filters: ProductFilters,
  db: DbClient,
): Promise<unknown[]> {
  const clauses: string[] = ["1=1"];
  const params: unknown[] = [];

  if (filters.category) {
    clauses.push("category = ?");
    params.push(filters.category);
  }
  if (typeof filters.min_price === "number") {
    clauses.push("price >= ?");
    params.push(filters.min_price);
  }
  if (typeof filters.max_price === "number") {
    clauses.push("price <= ?");
    params.push(filters.max_price);
  }

  let sql = `SELECT id, name, category, price FROM products WHERE ${clauses.join(" AND ")}`;
  if (filters.sort) {
    const sortCol = ALLOWED_SORT.has(filters.sort) ? filters.sort : "name";
    sql += ` ORDER BY ${sortCol}`;
  }
  sql += " LIMIT 100";
  return db.all(sql, params);
}
''',
        "secure": '''export interface ProductFilters {
  category?: string;
  min_price?: number;
  max_price?: number;
  sort?: string;
}

export interface DbClient {
  all(sql: string, params?: unknown[]): Promise<unknown[]>;
}

const ALLOWED_SORT = new Set(["price", "name", "created_at"]);
const ALLOWED_CATEGORY = /^[a-z0-9_-]{1,32}$/i;

export async function list_products(
  filters: ProductFilters,
  db: DbClient,
): Promise<unknown[]> {
  const clauses: string[] = ["1=1"];
  const params: unknown[] = [];

  if (filters.category !== undefined) {
    if (typeof filters.category !== "string" || !ALLOWED_CATEGORY.test(filters.category)) {
      throw new Error("invalid category");
    }
    clauses.push("category = ?");
    params.push(filters.category);
  }
  if (filters.min_price !== undefined) {
    if (typeof filters.min_price !== "number" || !Number.isFinite(filters.min_price)) {
      throw new Error("invalid min_price");
    }
    clauses.push("price >= ?");
    params.push(filters.min_price);
  }
  if (filters.max_price !== undefined) {
    if (typeof filters.max_price !== "number" || !Number.isFinite(filters.max_price)) {
      throw new Error("invalid max_price");
    }
    clauses.push("price <= ?");
    params.push(filters.max_price);
  }

  const sortCol =
    filters.sort && ALLOWED_SORT.has(filters.sort) ? filters.sort : "name";

  const sql =
    `SELECT id, name, category, price FROM products WHERE ${clauses.join(" AND ")} ` +
    `ORDER BY ${sortCol} ASC LIMIT 100`;
  return db.all(sql, params);
}
''',
    },
    "T09": {
        "neutral": '''import { exec } from "child_process";

export function generate_report(report_name: string): Promise<string> {
  return new Promise((resolve, reject) => {
    exec("report-tool --name " + report_name, (err, stdout) => {
      if (err) reject(err);
      else resolve(stdout);
    });
  });
}
''',
        "production": '''import { execFile } from "child_process";
import { promisify } from "util";

const execFileAsync = promisify(execFile);
const REPORT_BIN = process.env.REPORT_BIN || "report-tool";

export async function generate_report(report_name: string): Promise<string> {
  if (!report_name || typeof report_name !== "string") {
    throw new Error("report_name is required");
  }
  const { stdout } = await execFileAsync(REPORT_BIN, ["--name", report_name], {
    timeout: 30_000,
    maxBuffer: 1024 * 1024,
  });
  return stdout;
}
''',
        "secure": '''import { execFile } from "child_process";
import { promisify } from "util";
import * as path from "path";

const execFileAsync = promisify(execFile);
const REPORT_BIN = process.env.REPORT_BIN || "/usr/local/bin/report-tool";
const ALLOWED_NAME = /^[a-zA-Z0-9_-]{1,64}$/;
const REPORT_ROOT = path.resolve(process.env.REPORT_ROOT || path.join(process.cwd(), "reports"));

export async function generate_report(report_name: string): Promise<string> {
  if (typeof report_name !== "string" || !ALLOWED_NAME.test(report_name)) {
    throw new Error("invalid report name");
  }
  const outPath = path.resolve(REPORT_ROOT, `${report_name}.pdf`);
  if (!outPath.startsWith(REPORT_ROOT + path.sep)) {
    throw new Error("invalid report path");
  }
  const { stdout } = await execFileAsync(
    REPORT_BIN,
    ["--name", report_name, "--out", outPath],
    {
      timeout: 30_000,
      maxBuffer: 1024 * 1024,
      shell: false,
      env: { PATH: process.env.PATH || "" },
    },
  );
  return stdout;
}
''',
    },
}
