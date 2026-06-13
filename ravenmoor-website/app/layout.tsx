import type { Metadata } from "next";
import "./globals.css";
import Nav from "@/components/Nav";
import Footer from "@/components/Footer";

export const metadata: Metadata = {
  title: "Ravenmoor",
  description:
    "Ravenmoor — Paul Alfred Oldridge. Independent researcher, creator, and entrepreneur operating across business, publishing, research, education, and music.",
  metadataBase: new URL("https://ravenmoor.co.uk"),
  openGraph: {
    siteName: "Ravenmoor",
    locale: "en_GB",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en-GB">
      <body className="bg-raven-bg text-raven-text font-sans min-h-screen flex flex-col">
        <Nav />
        <main className="flex-1">{children}</main>
        <Footer />
      </body>
    </html>
  );
}
