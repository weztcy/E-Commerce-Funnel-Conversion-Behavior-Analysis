import type { Metadata } from "next";
import { Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";

const jakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-jakarta",
});

export const metadata: Metadata = {
  title: "E-Commerce Funnel & Conversion Behavior Analysis",
  description:
    "Dashboard analitik perilaku pengunjung, konversi funnel e-commerce, segmentasi sesi, dan performa kategori produk.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="id" className="dark">
      <body
        className={`${jakarta.variable} font-sans antialiased bg-[#070B14] text-slate-100 selection:bg-indigo-500/30`}
      >
        {children}
      </body>
    </html>
  );
}
