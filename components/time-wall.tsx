"use client";

import { useEffect, useMemo, useState } from "react";

import { asset } from "@/lib/asset";
import { prettyDate, type Photo } from "@/lib/photo-data";

type MonthGroup = {
  key: string;
  label: string;
  photos: Photo[];
};

type YearGroup = {
  key: string;
  photos: Photo[];
  months: MonthGroup[];
};

function groupPhotos(photos: Photo[]): YearGroup[] {
  const years = new Map<string, Map<string, Photo[]>>();

  for (const photo of [...photos].sort((a, b) =>
    `${b.date}-${b.id}`.localeCompare(`${a.date}-${a.id}`),
  )) {
    const year = photo.date ? photo.date.slice(0, 4) : "未知年份";
    const month = photo.date ? photo.date.slice(0, 7) : "unknown";
    const yearBucket = years.get(year) ?? new Map<string, Photo[]>();
    const monthBucket = yearBucket.get(month) ?? [];
    monthBucket.push(photo);
    yearBucket.set(month, monthBucket);
    years.set(year, yearBucket);
  }

  return [...years.entries()]
    .sort(([a], [b]) => b.localeCompare(a))
    .map(([year, months]) => {
      const allPhotos = [...months.values()].flat();
      return {
        key: year,
        photos: allPhotos,
        months: [...months.entries()]
          .sort(([a], [b]) => b.localeCompare(a))
          .map(([key, items]) => ({
            key,
            label: items[0]?.date
              ? `${Number(items[0].date.slice(5, 7))} 月`
              : "未标注日期",
            photos: items,
          })),
      };
    });
}

export default function TimeWall({ photos }: { photos: Photo[] }) {
  const [active, setActive] = useState<Photo | null>(null);
  const years = useMemo(() => groupPhotos(photos), [photos]);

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

  if (photos.length === 0) {
    return (
      <p className="photo-wall-empty">
        这里还空着。把照片放进相册，再整理一次就好。
      </p>
    );
  }

  return (
    <>
      <div className="time-wall">
        {years.map((year) => (
          <section className="time-year" key={year.key}>
            <header className="time-year-head">
              <span>{year.key}</span>
              <i>{year.photos.length} 张</i>
            </header>

            {year.months.map((month) => (
              <section className="time-month" key={month.key}>
                <div className="photo-group-head">
                  <span>{month.label}</span>
                  <i>{month.photos.length} 张</i>
                </div>
                <div className="photo-wall">
                  {month.photos.map((photo, index) => (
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
          </section>
        ))}
      </div>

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
