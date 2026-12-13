import type { Metadata } from "next";

import MessageBoard from "@/components/message-board";
import content from "@/content/likegirl.json";

export const metadata: Metadata = {
  title: `${content.site.title} — 留言板`,
};

export default function LeavingPage() {
  return <MessageBoard initial={content.messages} />;
}
