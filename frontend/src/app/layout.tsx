import type { Metadata } from "next";
import { Geist_Mono, Inter, Lora } from "next/font/google";
import { Providers } from "@/components/providers";
import "./globals.css";

const lora = Lora({
  subsets: ["latin"],
  variable: "--font-lora",
  weight: ["400", "500", "600"],
  style: ["normal", "italic"],
});

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
});

const geistMono = Geist_Mono({
  subsets: ["latin"],
  variable: "--font-geist-mono",
});

export const metadata: Metadata = {
  title: "Reflections — Honest Reckoning Grounded in the Record",
  description:
    "Bring the raw artifacts of your year, inspect patterns and blind spots, challenge conclusions, and leave with a grounded plan and private-safe monograph.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${lora.variable} ${inter.variable} ${geistMono.variable}`}
    >
      <body className="min-h-screen bg-ink text-paper antialiased">
        <a
          href="#main-content"
          className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:bg-seal focus:text-[#fffaf0] focus:px-4 focus:py-2 focus:app-kicker"
        >
          Skip to main content
        </a>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
