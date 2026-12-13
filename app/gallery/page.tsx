import type { Metadata } from "next";

import GalleryGrid from "@/components/gallery-grid";
import content from "@/content/likegirl.json";

export const metadata: Metadata = {
  title: `${content.site.title} — 恋爱相册`,
};

export default function GalleryPage() {
  return (
    <>
      <h4 className="text-ce central">记录下你的最美瞬间</h4>
      <GalleryGrid items={content.gallery} />
    </>
  );
}
