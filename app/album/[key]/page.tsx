import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import PhotoWall from "@/components/photo-wall";
import { photoData, photosForAlbum } from "@/lib/photo-data";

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

  const photos = photosForAlbum(album);
  const isTimeline = album.key === "timeline";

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
          <span>{photos.length} 张照片</span>
        </div>
      </header>

      <PhotoWall
        photos={photos}
        groupByMonth={isTimeline}
        emptyText="这一页还空着。把照片放进对应的文件夹，再整理一次就好。"
      />
    </>
  );
}
