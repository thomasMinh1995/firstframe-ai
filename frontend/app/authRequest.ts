import {recoveryAccount} from "./recoveryTickets";
type Identity = { uid: string; token: () => Promise<string> };
type Session = Identity & { controller: AbortController };

let session: Session | null = null;
const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const accountChanged = () => new Error("Tài khoản đã thay đổi. Hãy mở lại dự án.");

export function googleAuthEnabled() {
  return process.env.NEXT_PUBLIC_AUTH_MODE === "google";
}

export function setAuthSession(identity: Identity | null) {
  if (identity && session?.uid === identity.uid) {
    session.token = identity.token;
    return;
  }
  recoveryAccount(identity?.uid??null);
  const previous = session;
  session = identity ? { ...identity, controller: new AbortController() } : null;
  previous?.controller.abort(accountChanged());
}

function requestReauthentication() {
  if (typeof window !== "undefined") window.dispatchEvent(new Event("firstframe:reauthenticate"));
}

export async function authenticatedFetch(input: string, init?: RequestInit): Promise<Response> {
  if (!googleAuthEnabled()) return fetch(input, init);
  const origin = globalThis.location?.origin ?? "http://localhost:8000";
  const api = new URL(`${apiBase}/api/`, origin);
  const url = new URL(input, origin);
  if (!/^https?:$/.test(url.protocol) || url.origin !== api.origin || !url.pathname.startsWith(api.pathname)) {
    throw new Error("Yêu cầu nằm ngoài API FirstFrame.");
  }
  const started = session;
  if (!started) throw new Error("Hãy đăng nhập Google để tiếp tục.");
  let token: string;
  try { token = await started.token(); }
  catch {
    if (session !== started) throw accountChanged();
    requestReauthentication();
    throw new Error("Hãy đăng nhập lại. Nội dung chưa lưu vẫn được giữ.");
  }
  if (session !== started) throw accountChanged();
  const headers = new Headers(init?.headers);
  headers.set("Authorization", `Bearer ${token}`);
  const accountSignal = started.controller.signal;
  const signal = init?.signal ? AbortSignal.any([init.signal, accountSignal]) : accountSignal;
  const response = await fetch(url.href, { ...init, headers, signal, redirect: "error" });
  if (session !== started) throw accountChanged();
  if (response.status === 401) requestReauthentication();
  return response;
}

// A workflow that spans multiple requests must stay within the same sign-in.
export function currentAccount() {
  return googleAuthEnabled() ? session && {owner:"user:"+session.uid, signal:session.controller.signal}
    : {owner:"local", signal:undefined};
}
