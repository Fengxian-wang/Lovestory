"use client";

import { useEffect, useState } from "react";

type Photo = {
  src: string;
  title: string;
  date: string;
};

export default function GalleryGrid({ items }: { items: Photo[] }) {
  const [visible, setVisible] = useState(6);
  const [lightbox, setLightbox] = useState<Photo | null>(null);

  const hasMore = visible < items.length;

  useEffect(() => {
    if (!lightbox) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") setLightbox(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [lightbox]);

  return (
    <>
      <div className="row central gallery" id="photoGallery">
        {items.slice(0, visible).map((photo) => (
          <div className="img_card gallery-card" key={photo.src}>
            <div className="love_img">
              <img
                src={photo.src}
                alt={photo.title}
                onClick={() => setLightbox(photo)}
              />
              <div className="words">
                <i>{photo.date}</i>
                <span>{photo.title}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="load-more">
        <button
          className="lg-btn-alt"
          type="button"
          disabled={!hasMore}
          onClick={() => setVisible((count) => Math.min(count + 3, items.length))}
        >
          {hasMore ? (
            <>
              <svg className="icon" viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M20 11a8 8 0 1 0-2.3 5.7l1.4 1.4A10 10 0 1 1 22 12h-2Z"
                  fill="currentColor"
                />
              </svg>
              加载更多
            </>
          ) : (
            "暂无更多数据"
          )}
        </button>
      </div>

      {lightbox ? (
        <div
          className="lg-lightbox"
          role="dialog"
          aria-modal="true"
          onClick={() => setLightbox(null)}
        >
          <span className="lg-lightbox-close" aria-hidden="true">
            ×
          </span>
          <img
            src={lightbox.src}
            alt={lightbox.title}
            onClick={(event) => event.stopPropagation()}
          />
          <div className="lg-lightbox-caption">
            <i>{lightbox.date}</i>
            <span>{lightbox.title}</span>
          </div>
        </div>
      ) : null}
    </>
  );
}
