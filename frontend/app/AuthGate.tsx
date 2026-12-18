"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import { accountCopy } from "./accountCopy";
import { LanguagePicker, useLabels } from "./UiLanguage";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { authenticatedFetch, googleAuthEnabled, setAuthSession } from "./authRequest";
import { googleConfigured, loadGoogleAuth, type GoogleUser } from "./googleAuth";

type Account = { uid: string; name: string; is_admin: boolean };
type GoogleAuth = Awaited<ReturnType<typeof loadGoogleAuth>>;
const base = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

function isAccount(value: unknown, uid: string): value is Account {
  if (!value || typeof value !== "object") return false;
  const account = value as Partial<Account>;
  return account.uid === uid && typeof account.name === "string" && typeof account.is_admin === "boolean";
}

export default function AuthGate({ children }: { children: ReactNode }) {
  const path = usePathname();
  if (path === "/") return children;
  const header = path === "/workspace" || path === "/library" ? null
    : <div className="language-bar"><LanguagePicker /></div>;
  const content = <>{header}{children}</>;
  return googleAuthEnabled() ? <GoogleGate path={path}>{content}</GoogleGate>
    : <>{content}<ToolsFooter path={path} /></>;
}

function ToolsFooter({ path }: { path: string }) {
  const t = useLabels(accountCopy);
  return (path === "/workspace" || path === "/library") && <nav className="tools-footer" aria-label={t("Công cụ phụ")}>
    <a href="/tools">{t("Công cụ")}</a>
  </nav>;
}

function GoogleGate({ children, path }: { children: ReactNode; path: string }) {
  const t = useLabels(accountCopy);
  const [account, setAccount] = useState<Account | null>(null);
  const [loading, setLoading] = useState(googleConfigured);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<keyof typeof accountCopy | "">("");
  const [notice, setNotice] = useState<keyof typeof accountCopy | "">("");
  const [expired, setExpired] = useState(false);
  const client = useRef<GoogleAuth | null>(null);
  const refresh = useRef<((user: GoogleUser | null) => Promise<void>) | null>(null);

  useEffect(() => {
    if (!googleConfigured) return;
    let active = true, generation = 0, uid: string | undefined;
    let unsubscribe: (() => void) | undefined;
    async function identify(user: GoogleUser | null) {
      if (!active) return;
      const version = ++generation;
      if (uid !== user?.uid) setAccount(null);
      uid = user?.uid;
      setAuthSession(user ? { uid: user.uid, token: () => user.getIdToken() } : null);
      if (!user) { setExpired(false); setLoading(false); return; }
      try {
        const response = await authenticatedFetch(`${base}/api/auth/me`, { cache: "no-store" });
        const profile: unknown = await response.json();
        if (!response.ok || !isAccount(profile, user.uid)) throw new Error("Chưa xác nhận được tài khoản FirstFrame.");
        if (active && version === generation) { setAccount(profile); setExpired(false); setError(""); setNotice(""); }
      } catch {
        if (active && version === generation) setError("Chưa xác nhận được tài khoản FirstFrame. Hãy thử đăng nhập lại.");
      } finally {
        if (active && version === generation) setLoading(false);
      }
    }
    const reauthenticate = () => setExpired(true);
    window.addEventListener("firstframe:reauthenticate", reauthenticate);
    void loadGoogleAuth().then((sdk) => {
      if (!active) return;
      client.current = sdk;
      refresh.current = identify;
      unsubscribe = sdk.watch(user => { void identify(user); });
    }).catch(() => {
      if (active) { setError("Không tải được đăng nhập Google. Hãy tải lại trang để thử lại."); setLoading(false); }
    });
    return () => {
      active = false;
      unsubscribe?.();
      client.current = null;
      refresh.current = null;
      setAuthSession(null);
      window.removeEventListener("firstframe:reauthenticate", reauthenticate);
    };
  }, []);

  async function login() {
    const sdk = client.current;
    if (!sdk || busy) return;
    setBusy(true); setError(""); setNotice("");
    try { await sdk.login(!!account); await refresh.current?.(sdk.currentUser()); }
    catch (caught) {
      const code = caught instanceof Error && "code" in caught ? caught.code : undefined;
      if (account) {
        setError("Hãy xác nhận lại bằng cùng tài khoản Google.");
      } else if (code === "auth/popup-closed-by-user") {
        setNotice("Bạn đã đóng cửa sổ Google. Bạn có thể thử lại.");
      } else if (code === "auth/popup-blocked") {
        setError("Trình duyệt đã chặn cửa sổ Google. Hãy cho phép cửa sổ bật lên rồi thử lại.");
      } else {
        setError("Chưa đăng nhập được. Hãy thử lại.");
      }
    } finally { setBusy(false); }
  }

  async function logout() {
    const sdk = client.current;
    if (!sdk || busy) return;
    if (!window.dispatchEvent(new Event("beforeunload", { cancelable: true }))) {
      setError("Còn thay đổi chưa lưu hoặc thao tác đang chạy. Hãy lưu xong trước khi đăng xuất.");
      return;
    }
    setBusy(true);
    try { await sdk.logout(); await refresh.current?.(sdk.currentUser()); setError(""); }
    catch { setError("Chưa đăng xuất được. Hãy thử lại."); }
    finally { setBusy(false); }
  }

  if (loading) return <main className="panel google-sign-in"><LanguagePicker /><p role="status">{t("Đang kiểm tra đăng nhập…")}</p></main>;
  if (!account) return <main className="panel google-sign-in" aria-labelledby="google-sign-in-title">
    <LanguagePicker />
    <h1 id="google-sign-in-title">{t("Đăng nhập FirstFrame")}</h1>
    <p>{t("Đăng nhập để tạo và mở lại kịch bản của bạn.")}</p>
    {googleConfigured ? <button type="button" disabled={busy || !client.current} onClick={() => void login()}>{t("Tiếp tục với Google")}</button>
      : <p role="status">{t("Đăng nhập Google chưa được cấu hình.")}</p>}
    <p className="google-sign-in-notice" role="status">{busy ? t("Đang chờ xác thực với Google…") : notice && t(notice)}</p>
    {error && <p role="alert">{t(error)}</p>}
    <Link href="/">{t("Quay lại trang giới thiệu")}</Link>
  </main>;
  return <>
    <aside className="account-bar" aria-label={t("Tài khoản")}>
      <span>{account.name}</span>
      <button className="secondary" type="button" disabled={busy} onClick={() => void logout()}>{t("Đăng xuất")}</button>
      {expired && <p role="status">{t("Phiên đăng nhập cần xác nhận lại. Nội dung đang sửa vẫn được giữ.")}{" "}
        <button type="button" disabled={busy} onClick={() => void login()}>{t("Đăng nhập lại với cùng tài khoản")}</button></p>}
      {error && <p role="alert">{t(error)}</p>}
    </aside>
    {["/datasets", "/demo", "/tools"].includes(path) && !account.is_admin
      ? <main className="panel"><LanguagePicker /><h1>{t("Trang dành cho quản trị viên")}</h1><Link href="/workspace">{t("Về không gian viết")}</Link></main>
      : <div key={account.uid}>{children}</div>}
    {account.is_admin && <ToolsFooter path={path} />}
  </>;
}
