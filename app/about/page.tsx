import type { Metadata } from "next";

import AboutChat from "@/components/about-chat";
import content from "@/content/likegirl.json";

export const metadata: Metadata = {
  title: `${content.site.title} — 关于我们`,
};

export default function AboutPage() {
  return (
    <>
      <h4 className="text-ce central about-heading">
        与 <i>{content.about.title}</i>小站对话中...
      </h4>
      <AboutChat script={content.about} />
    </>
  );
}
