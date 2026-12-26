export type Player = {email: string; name: string; totpEnabled: boolean; avatar?: string|null};
export type TwoFactorSetup = {secret: string; qrPng: string};

type ApiUser = {email: string; name: string; totp_enabled: boolean};
type AuthPayload = {access: string; refresh: string; user: ApiUser};
const KEY = "melen-session";

function mapUser(user: ApiUser): Player {
  return {email: user.email, name: user.name, totpEnabled: user.totp_enabled};
}

function load(): {access: string; refresh: string} | null {
  try {
    const data = JSON.parse(localStorage.getItem(KEY) || "");
    if (data && typeof data.access === "string" && typeof data.refresh === "string") return data;
  } catch { /* session absente ou illisible */ }
  return null;
}

function save(access: string, refresh: string) {
  localStorage.setItem(KEY, JSON.stringify({access, refresh}));
}

export function clearSession() {
  localStorage.removeItem(KEY);
}

async function read(res: Response) {
  const data = await res.json().catch(() => ({}));
  return {ok: res.ok, status: res.status, data: data as Record<string, unknown>};
}

async function post(path: string, body: unknown, access?: string) {
  const multipart = body instanceof FormData;
  const headers: Record<string, string> = multipart ? {} : {"Content-Type": "application/json"};
  if (access) headers.Authorization = `Bearer ${access}`;
  return read(await fetch(path, {method: "POST", headers, body: multipart ? body : JSON.stringify(body)}));
}

function storePayload(data: Record<string, unknown>): Player {
  const payload = data as unknown as AuthPayload;
  save(payload.access, payload.refresh);
  return mapUser(payload.user);
}

function failure(data: Record<string, unknown>, fallback: string) {
  return {error: typeof data.error === "string" ? data.error : fallback};
}

export async function registerAccount(name: string, email: string, password: string) {
  const result = await post("/api/auth/register", {name, email, password});
  if (!result.ok) return failure(result.data, "Inscription impossible.");
  return {player: storePayload(result.data)};
}

export async function loginAccount(email: string, password: string) {
  const result = await post("/api/auth/login", {email, password});
  if (!result.ok) return failure(result.data, "Connexion impossible.");
  if (result.data.mfa_required === true && typeof result.data.challenge === "string") return {challenge: result.data.challenge};
  return {player: storePayload(result.data)};
}

export async function verifyTwoFactor(challenge: string, code: string) {
  const result = await post("/api/auth/verify", {challenge, code});
  if (!result.ok) return failure(result.data, "Code refusé.");
  return {player: storePayload(result.data)};
}

async function refreshSession() {
  const stored = load();
  if (!stored) return null;
  const result = await post("/api/auth/refresh", {refresh: stored.refresh});
  if (!result.ok || typeof result.data.access !== "string" || typeof result.data.refresh !== "string") {
    clearSession();
    return null;
  }
  save(result.data.access, result.data.refresh);
  return result.data.access;
}

export async function withAccess(path: string, method: "GET" | "POST", body?: unknown) {
  const stored = load();
  if (!stored) return {ok: false, status: 401, data: {error: "Authentification requise."}};
  const send = async (access: string) => {
    if (method === "GET") return read(await fetch(path, {headers: {Authorization: `Bearer ${access}`}}));
    return post(path, body ?? {}, access);
  };
  let result = await send(stored.access);
  if (result.status !== 401) return result;
  const access = await refreshSession();
  if (!access) return result;
  return send(access);
}

export async function restoreSession(): Promise<Player | null> {
  if (!load()) return null;
  try {
    const result = await withAccess("/api/auth/me", "GET");
    const user = result.data.user as ApiUser | undefined;
    if (!result.ok || !user) {
      if (result.status === 401) clearSession();
      return null;
    }
    return mapUser(user);
  } catch {
    return null;
  }
}

export async function logoutAccount() {
  const stored = load();
  if (stored) await post("/api/auth/logout", {refresh: stored.refresh}).catch(() => undefined);
  clearSession();
}

export async function setupTwoFactor() {
  const result = await withAccess("/api/auth/2fa/setup", "POST", {});
  if (!result.ok || typeof result.data.secret !== "string" || typeof result.data.qr_png !== "string") {
    return failure(result.data, "Activation impossible.");
  }
  return {setup: {secret: result.data.secret, qrPng: result.data.qr_png}};
}

export async function confirmTwoFactor(code: string) {
  const result = await withAccess("/api/auth/2fa/confirm", "POST", {code});
  const user = result.data.user as ApiUser | undefined;
  const recoveryCodes = result.data.recovery_codes;
  if (!result.ok || !user || !Array.isArray(recoveryCodes)) return failure(result.data, "Code refusé.");
  return {player: mapUser(user), recoveryCodes: recoveryCodes.filter((item): item is string => typeof item === "string")};
}

export async function disableTwoFactor(password: string, code: string) {
  const result = await withAccess("/api/auth/2fa/disable", "POST", {password, code});
  const user = result.data.user as ApiUser | undefined;
  if (!result.ok || !user) return failure(result.data, "Désactivation impossible.");
  return {player: mapUser(user)};
}
