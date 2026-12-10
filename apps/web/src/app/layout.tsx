import type { Metadata } from "next";
import { AuthProvider } from "@/lib/auth/AuthContext";
import { ToastProvider } from "@/components/feedback/Toast";
import "@/styles/globals.css";

export const metadata: Metadata = {
  title: "DialNest — Multi-Tenant CRM & AI Call Intelligence",
  description:
    "India-first B2B CRM and evidence-linked AI call intelligence workspace for business owners and teams.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">
        <ToastProvider>
          <AuthProvider>{children}</AuthProvider>
        </ToastProvider>
      </body>
    </html>
  );
}
