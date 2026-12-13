import Link from "next/link";

import { asset } from "@/lib/asset";
import type { Section } from "@/lib/photo-data";

type Props = {
  sections: Section[];
};

export default function SectionGrid({ sections }: Props) {
  if (sections.length === 0) {
    return (
      <p className="photo-wall-empty">
        这一页还空着。等有照片放进来，再慢慢补。
      </p>
    );
  }

  return (
    <div className="album-grid section-grid">
      {sections.map((section) => (
        <Link
          className="album-card section-card"
          href={`/album/${section.albumKey}/${section.key}`}
          key={`${section.albumKey}-${section.key}`}
        >
          <div className="album-cover">
            <img src={asset(section.cover)} alt="" />
            <span className="album-count">{section.countLabel}</span>
          </div>
          <div className="album-copy">
            <div className="album-copy-main">
              <h3>{section.name}</h3>
              <p>{section.subtitle}</p>
              {section.dateRange ? (
                <span className="section-date-range">{section.dateRange}</span>
              ) : null}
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
