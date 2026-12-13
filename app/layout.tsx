import type { Metadata } from "next";
import type { ReactNode } from "react";

import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";
import Sidebar from "@/components/sidebar";
import content from "@/content/likegirl.json";

import "./globals.css";

export const metadata: Metadata = {
  title: content.site.title,
  description: content.site.tagline,
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="zh-CN">
      <body>
        <SiteHeader
          title={content.site.title}
          version={content.site.version}
          tagline={content.site.tagline}
        />
        <main>{children}</main>
        <SiteFooter />
        <Sidebar />
      </body>
    </html>
  );
}
