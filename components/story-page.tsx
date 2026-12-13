import Link from "next/link";

import { asset } from "@/lib/asset";
import { prettyDate, type Story } from "@/lib/photo-data";

export default function StoryPage({ story }: { story: Story }) {
  return (
    <>
      <header className="album-head story-head">
        <Link className="album-back" href="/">
          ← 回到照片墙
        </Link>
        <p className="eyebrow">ABOUT US</p>
        <h2>{story.title}</h2>
        <p className="album-subtitle">{story.subtitle}</p>
      </header>

      <article className="story">
        <div className="story-photos">
          {story.photos.map((photo, index) => (
            <figure
              className={`story-photo story-photo-${index === 0 ? "main" : "side"}`}
              key={photo.id}
            >
              <img src={asset(photo.src)} alt={photo.caption || ""} />
              <figcaption>
                <span>{prettyDate(photo.date)}</span>
                {photo.caption ? <i>{photo.caption}</i> : null}
              </figcaption>
            </figure>
          ))}
        </div>

        <div className="story-body">
          <p className="story-lead">
            这一页不按时间排，也不按地点排。只写我们怎么走到这里。
          </p>

          {story.chapters.map((chapter, index) => (
            <section className="story-chapter" key={chapter.title}>
              <span className="story-index">
                {String(index + 1).padStart(2, "0")}
              </span>
              <div>
                <h3>{chapter.title}</h3>
                <p>{chapter.text}</p>
              </div>
            </section>
          ))}
        </div>
      </article>
    </>
  );
}
