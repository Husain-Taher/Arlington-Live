import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Arlington Live | Intelligent Navigation Platform & Digital Twin",
  description: "Arlington-first navigation system combining open geospatial data, routing intelligence, signal phase prediction, and an adaptive driver UI.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="antialiased bg-[#0a0d14] text-slate-100 min-h-screen overflow-hidden">
        {children}
      </body>
    </html>
  );
}
