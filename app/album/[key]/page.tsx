import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import SectionGrid from "@/components/section-grid";
import StoryPage from "@/components/story-page";
import TimeWall from "@/components/time-wall";
import {
  photoData,
  photosForAlbum,
  sectionsForAlbum,
} from "@/lib/photo-data";

type Props = {
  params: Promise<{ key: string }>;
};

export const dynamicParams = false;

export function generateStaticParams() {
  return photoData.albums.map((album) => ({ key: album.key }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { key } = await params;
  const album = photoData.albums.find((item) => item.key === key);
  return {
    title: album ? `${album.name} — LoveStory` : "LoveStory",
    description: album?.subtitle,
  };
}

export default async function AlbumPage({ params }: Props) {
  const { key } = await params;
  const album = photoData.albums.find((item) => item.key === key);

  if (!album) {
    notFound();
  }

  if (album.kind === "story") {
    return <StoryPage story={photoData.story} />;
  }

  const sections = sectionsForAlbum(album.key);
  const photos = photosForAlbum(album);
  const isLibrary = album.kind === "library";
  const ruleText = isLibrary
    ? `${photos.length} 张照片`
    : album.kind === "collection"
      ? `${sections.length} 组 · ${album.countLabel}`
      : album.countLabel;

  return (
    <>
      <header className="album-head">
        <Link className="album-back" href="/">
          ← 回到照片墙
        </Link>
        <p className="eyebrow">OUR PHOTO ALBUM</p>
        <h2>{album.name}</h2>
        <p className="album-subtitle">{album.subtitle}</p>
        <div className="album-rule">
          <span>{ruleText}</span>
        </div>
      </header>

      {isLibrary ? (
        <TimeWall photos={photos} />
      ) : (
        <SectionGrid sections={sections} />
      )}
    </>
  );
}
