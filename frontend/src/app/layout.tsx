import type { Metadata } from "next";
import { Plus_Jakarta_Sans, Inter } from "next/font/google";
import "./globals.css";

const jakarta = Plus_Jakarta_Sans({
  variable: "--font-jakarta",
  subsets: ["latin"],
  weight: ["400", "500", "600", "700", "800"],
  display: "swap",
});

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700"],
  display: "swap",
});

export const metadata: Metadata = {
  title: "COEUS — Total Mental Wellness. Uncompromising Privacy.",
  description:
    "A private, clinically grounded sanctuary for your mind. Encrypted mood tracking, compassionate clinical matching, and therapist care without ever compromising your personal data.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${jakarta.variable} ${inter.variable} scroll-smooth`}>
      <body className="min-h-screen bg-primary-canvas text-deep-teal font-sans selection:bg-mist-green selection:text-deep-teal">
        {children}
      </body>
    </html>
  );
}
