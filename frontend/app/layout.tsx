import type { Metadata } from "next";
import AuthGate from "./AuthGate";
import "./globals.css";
import "./typography.css";

export const metadata: Metadata = {
  title: "FirstFrame AI",
  description: "Phát triển và sửa câu chuyện đầu tiên của bạn cùng FirstFrame.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="vi">
      <body><AuthGate>{children}</AuthGate></body>
    </html>
  );
}
