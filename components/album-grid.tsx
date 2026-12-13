import Link from "next/link";

import { asset } from "@/lib/asset";
import type { Album } from "@/lib/photo-data";

export default function AlbumGrid({ albums }: { albums: Album[] }) {
  return (
    <div className="album-grid">
      {albums.map((album, index) => (
        <Link
          className={`album-card album-card-${index % 6} album-kind-${album.kind}`}
          href={`/album/${album.key}`}
          key={album.key}
        >
          <div className="album-cover">
            <img src={asset(album.cover)} alt="" />
            <span className="album-count">{album.countLabel}</span>
          </div>
          <div className="album-copy">
            <div>
              <h3>{album.name}</h3>
              <p>{album.subtitle}</p>
            </div>
            <span className="album-arrow" aria-hidden="true">
              →
            </span>
          </div>
        </Link>
      ))}
    </div>
  );
}
