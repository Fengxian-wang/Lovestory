import generated from "@/content/photos.generated.json";

export type Photo = {
  id: string;
  src: string;
  thumb: string;
  albumKey: string;
  album: string;
  date: string;
  caption: string;
  width: number;
  height: number;
};

export type Album = {
  key: string;
  name: string;
  subtitle: string;
  kind: "virtual" | "folder";
  folder?: string;
  count: number;
  cover: string;
};

export type PhotoData = {
  generatedAt: string;
  albums: Album[];
  photos: Photo[];
};

export const photoData = generated as PhotoData;

export function photosForAlbum(album: Album): Photo[] {
  if (album.key === "all") {
    return [...photoData.photos].sort((a, b) =>
      `${b.date}-${b.id}`.localeCompare(`${a.date}-${a.id}`),
    );
  }
  if (album.key === "timeline") {
    return [...photoData.photos].sort((a, b) =>
      `${a.date}-${a.id}`.localeCompare(`${b.date}-${b.id}`),
    );
  }
  return photoData.photos
    .filter((photo) => photo.albumKey === album.key)
    .sort((a, b) => `${a.date}-${a.id}`.localeCompare(`${b.date}-${b.id}`));
}

export function prettyDate(date: string): string {
  return date ? date.replaceAll("-", ".") : "";
}
