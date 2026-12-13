import generated from "@/content/photos.generated.json";

export type Photo = {
  id: string;
  src: string;
  thumb: string;
  albumKey: string;
  album: string;
  sectionKey: string;
  section: string;
  folder: string;
  date: string;
  caption: string;
  width: number;
  height: number;
  collections: string[];
};

export type AlbumKind = "library" | "shelf" | "collection" | "story";

export type Album = {
  key: string;
  name: string;
  subtitle: string;
  kind: AlbumKind;
  count: number;
  countLabel: string;
  cover: string;
};

export type Section = {
  albumKey: string;
  key: string;
  name: string;
  subtitle: string;
  kind: "folder" | "collection";
  folder: string;
  count: number;
  countLabel: string;
  cover: string;
  dateRange: string;
};

export type StoryChapter = {
  title: string;
  text: string;
};

export type Story = {
  title: string;
  subtitle: string;
  photos: Photo[];
  chapters: StoryChapter[];
};

export type PhotoData = {
  generatedAt: string;
  albums: Album[];
  sections: Section[];
  photos: Photo[];
  story: Story;
};

export const photoData = generated as PhotoData;

function byDateAsc(a: Photo, b: Photo) {
  return `${a.date}-${a.id}`.localeCompare(`${b.date}-${b.id}`);
}

function byDateDesc(a: Photo, b: Photo) {
  return `${b.date}-${b.id}`.localeCompare(`${a.date}-${a.id}`);
}

export function sectionsForAlbum(albumKey: string): Section[] {
  return photoData.sections.filter((section) => section.albumKey === albumKey);
}

export function sectionFor(albumKey: string, sectionKey: string): Section | undefined {
  return photoData.sections.find(
    (section) => section.albumKey === albumKey && section.key === sectionKey,
  );
}

export function photosForAlbum(album: Album): Photo[] {
  if (album.key === "all") {
    return [...photoData.photos].sort(byDateDesc);
  }
  if (album.key === "years") {
    const ids = new Set(
      photoData.sections
        .filter((section) => section.albumKey === "years")
        .flatMap((section) =>
          photoData.photos
            .filter((photo) => photo.collections.includes(section.key))
            .map((photo) => photo.id),
        ),
    );
    return photoData.photos
      .filter((photo) => ids.has(photo.id))
      .sort(byDateAsc);
  }
  if (album.key === "about") {
    return albumStoryPhotos();
  }
  return photoData.photos
    .filter((photo) => photo.albumKey === album.key)
    .sort(byDateAsc);
}

export function photosForSection(albumKey: string, sectionKey: string): Photo[] {
  if (albumKey === "years") {
    return photoData.photos
      .filter((photo) => photo.collections.includes(sectionKey))
      .sort(byDateAsc);
  }
  return photoData.photos
    .filter(
      (photo) =>
        photo.albumKey === albumKey && photo.sectionKey === sectionKey,
    )
    .sort(byDateAsc);
}

export function albumStoryPhotos(): Photo[] {
  return photoData.story.photos;
}

export function prettyDate(date: string): string {
  return date ? date.replaceAll("-", ".") : "";
}

export function dayLabel(date: string): string {
  if (!date) return "未标注日期";
  const [year, month, day] = date.split("-");
  return `${year} 年 ${Number(month)} 月 ${Number(day)} 日`;
}
