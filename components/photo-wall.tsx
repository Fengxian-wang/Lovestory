"use client";

import { useEffect, useMemo, useState } from "react";

import { asset } from "@/lib/asset";
import { dayLabel, prettyDate, type Photo } from "@/lib/photo-data";

type Props = {
  photos: Photo[];
  groupBy?: "none" | "month" | "day";
  emptyText?: string;
};

function monthLabel(date: string): string {
  if (!date) return "未标注日期";
  const [year, month] = date.split("-");
  return `${year} 年 ${Number(month)} 月`;
}

export default function PhotoWall({
  photos,
  groupBy = "none",
  emptyText = "这一页还空着。",
}: Props) {
  const [active, setActive] = useState<Photo | null>(null);

  useEffect(() => {
    if (!active) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") setActive(null);
    };
    document.body.classList.add("is-lightbox-open");
    window.addEventListener("keydown", onKey);
    return () => {
      document.body.classList.remove("is-lightbox-open");
      window.removeEventListener("keydown", onKey);
    };
  }, [active]);

  const groups = useMemo(() => {
    if (groupBy === "none") return [{ key: "all", label: "", photos }];
    const buckets = new Map<string, Photo[]>();
    for (const photo of photos) {
      const key =
        groupBy === "day"
          ? photo.date || "unknown"
          : photo.date
            ? photo.date.slice(0, 7)
            : "unknown";
      const bucket = buckets.get(key) ?? [];
      bucket.push(photo);
      buckets.set(key, bucket);
    }
    return [...buckets.entries()]
      .sort(([a], [b]) => a.localeCompare(b))
      .map(([key, items]) => ({
        key,
        label:
          groupBy === "day"
            ? dayLabel(items[0]?.date ?? "")
            : monthLabel(items[0]?.date ?? ""),
        photos: items,
      }));
  }, [groupBy, photos]);

  if (photos.length === 0) {
    return <p className="photo-wall-empty">{emptyText}</p>;
  }

  return (
    <>
      {groups.map((group) => (
        <section className="photo-group" key={group.key}>
          {group.label ? (
            <div className="photo-group-head">
              <span>{group.label}</span>
              <i>{group.photos.length} 张</i>
            </div>
          ) : null}
          <div className="photo-wall">
            {group.photos.map((photo, index) => (
              <button
                className="photo-tile"
                key={photo.id}
                type="button"
                style={{ animationDelay: `${Math.min(index, 12) * 35}ms` }}
                onClick={() => setActive(photo)}
                aria-label={photo.caption || `${photo.date} 的照片`}
              >
                <img
                  src={asset(photo.thumb)}
                  alt={photo.caption || ""}
                  loading="lazy"
                />
                <span className="photo-shade" aria-hidden="true" />
                {photo.caption ? (
                  <span className="photo-caption">{photo.caption}</span>
                ) : null}
                <span className="photo-date">{prettyDate(photo.date)}</span>
              </button>
            ))}
          </div>
        </section>
      ))}

      {active ? (
        <div
          className="lg-lightbox photo-lightbox"
          role="dialog"
          aria-modal="true"
          aria-label={active.caption || "照片预览"}
          onClick={() => setActive(null)}
        >
          <button
            className="lg-lightbox-close"
            type="button"
            onClick={() => setActive(null)}
            aria-label="关闭"
          >
            ×
          </button>
          <img
            src={asset(active.src)}
            alt={active.caption || ""}
            onClick={(event) => event.stopPropagation()}
          />
          <div className="lg-lightbox-caption">
            <i>{prettyDate(active.date)}</i>
            <span>{active.caption || "这一张，先不写字。"}</span>
          </div>
        </div>
      ) : null}
    </>
  );
}
