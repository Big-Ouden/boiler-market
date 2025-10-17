import "@/styles/globals.css";
import { Metadata, Viewport } from "next";
import { Link } from "@heroui/link";
import clsx from "clsx";

import { Providers } from "./providers";

import { siteConfig } from "@/config/site";
import { fontSans } from "@/config/fonts";
import { Navbar } from "@/components/navbar";

export const metadata: Metadata = {
  title: {
    default: siteConfig.name,
    template: `%s - ${siteConfig.name}`,
  },
  description: siteConfig.description,
  icons: {
    icon: "/favicon.ico",
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "white" },
    { media: "(prefers-color-scheme: dark)", color: "black" },
  ],
};


export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  // Check if the current route is the landing page
  const isLandingPage = typeof window !== 'undefined' && window.location.pathname === '/landing';
  
  return (
    <html suppressHydrationWarning lang="en">
      <head />
      <body
        className={clsx(
          "min-h-screen text-foreground bg-background font-sans antialiased",
          fontSans.variable,
        )}
      >
        <Providers themeProps={{ attribute: "class", defaultTheme: "dark" }}>
          <div className="relative flex flex-col h-screen">
            {!isLandingPage && <Navbar />}
            <main className={`container mx-auto max-w-[93vw] px-6 flex-grow ${!isLandingPage ? 'pt-6' : ''}`}>
              {children}
            </main>
            <footer className="w-full flex items-center justify-center py-3">
              <p className="text-default-600">Powered by <span className="bg-gradient-to-tr from-blue-boiler-dark to-blue-boiler-light bg-clip-text text-transparent font-bold">Boilermarket</span></p>
            </footer>
          </div>
        </Providers>
      </body>
    </html>
  );
}
