// Load only the two version-pinned browser modules needed for Google sign-in.
const firebaseBase = "https://www.gstatic.com/firebasejs/13.4.0";
const config = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY,
  authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN,
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID,
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID,
};

export const googleConfigured = Object.values(config).every(Boolean);
export type GoogleUser = { uid: string; getIdToken: (forceRefresh?: boolean) => Promise<string> };

type Auth = { currentUser: GoogleUser | null };
type Provider = { setCustomParameters: (parameters: Record<string, string>) => void };
type FirebaseAuth = {
  getAuth: (app: unknown) => Auth;
  GoogleAuthProvider: new () => Provider;
  onIdTokenChanged: (auth: Auth, listener: (user: GoogleUser | null) => void) => () => void;
  signInWithPopup: (auth: Auth, provider: Provider) => Promise<unknown>;
  reauthenticateWithPopup: (user: GoogleUser, provider: Provider) => Promise<{ user: GoogleUser }>;
  signOut: (auth: Auth) => Promise<void>;
};

export async function loadGoogleAuth() {
  const [apps, sdk]: [{ getApps: () => unknown[]; initializeApp: (options: typeof config) => unknown }, FirebaseAuth] =
    await Promise.all([
      import(/* webpackIgnore: true */ `${firebaseBase}/firebase-app.js`),
      import(/* webpackIgnore: true */ `${firebaseBase}/firebase-auth.js`),
    ]);
  const auth = sdk.getAuth(apps.getApps()[0] ?? apps.initializeApp(config));
  return {
    currentUser: () => auth.currentUser,
    watch: (listener: (user: GoogleUser | null) => void) => sdk.onIdTokenChanged(auth, listener),
    async login(reauthenticate: boolean) {
      const provider = new sdk.GoogleAuthProvider();
      provider.setCustomParameters({ prompt: "select_account" });
      if (!reauthenticate) { await sdk.signInWithPopup(auth, provider); return; }
      if (!auth.currentUser) throw new Error("Không tìm thấy phiên hiện tại.");
      const { user } = await sdk.reauthenticateWithPopup(auth.currentUser, provider);
      await user.getIdToken(true);
    },
    logout: () => sdk.signOut(auth),
  };
}
