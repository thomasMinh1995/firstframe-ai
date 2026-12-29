import type { Metadata } from "next";
import { cookies } from "next/headers";
import AuthGate from "./AuthGate";
import { UiLanguageProvider } from "./UiLanguage";
import { interfaceCopy, readUiLanguage, uiCookie } from "./language";
import "./globals.css";
import "./screenplayImport/import.css";
import "./typography.css";
import "./interfaceLanguage.css";

const enabled = process.env.NEXT_PUBLIC_ENABLE_UI_LANGUAGE === "true";

async function initialLanguage() {
  return enabled ? readUiLanguage((await cookies()).get(uiCookie)?.value) : "vi";
}

export async function generateMetadata(): Promise<Metadata> {
  const { title, description } = interfaceCopy[await initialLanguage()];
  return { title, description };
}

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const language = await initialLanguage();
  return (
    <html lang={language}>
      <body>
        <UiLanguageProvider initial={language} enabled={enabled}>
          <AuthGate>{children}</AuthGate>
        </UiLanguageProvider>
      </body>
    </html>
  );
}
