import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import PhotoWall from "@/components/photo-wall";
import {
  photoData,
  photosForSection,
  sectionFor,
} from "@/lib/photo-data";

type Props = {
  params: Promise<{ key: string; section: string }>;
};

export const dynamicParams = false;

export function generateStaticParams() {
  return photoData.sections.map((section) => ({
    key: section.albumKey,
    section: section.key,
  }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { key, section: sectionKey } = await params;
  const album = photoData.albums.find((item) => item.key === key);
  const section = sectionFor(key, sectionKey);
  return {
    title: section
      ? `${section.name} · ${album?.name ?? "LoveStory"} — LoveStory`
      : "LoveStory",
    description: section?.subtitle,
  };
}

export default async function SectionPage({ params }: Props) {
  const { key, section: sectionKey } = await params;
  const album = photoData.albums.find((item) => item.key === key);
  const section = sectionFor(key, sectionKey);

  if (!album || !section) {
    notFound();
  }

  const photos = photosForSection(key, section.key);
  const groupBy =
    key === "travel" || key === "today" ? ("day" as const) : ("month" as const);

  return (
    <>
      <header className="album-head section-head">
        <Link className="album-back" href={`/album/${album.key}`}>
          ← 回到{album.name}
        </Link>
        <p className="eyebrow">{album.name}</p>
        <h2>{section.name}</h2>
        <p className="album-subtitle">{section.subtitle}</p>
        <div className="album-rule">
          <span>
            {section.count} 张
            {section.dateRange ? ` · ${section.dateRange}` : ""}
          </span>
        </div>
      </header>

      <PhotoWall
        photos={photos}
        groupBy={groupBy}
        emptyText="这一页还空着。等有照片放进来，再慢慢补。"
      />
    </>
  );
}
