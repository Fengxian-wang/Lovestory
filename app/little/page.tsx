import type { Metadata } from "next";
import Link from "next/link";

import { ChevronDownIcon, HeartIcon } from "@/components/icons";
import content from "@/content/likegirl.json";

export const metadata: Metadata = {
  title: `${content.site.title} — 点点滴滴`,
};

export default function LittlePage() {
  return (
    <div className="central">
      <div className="title">
        <h1>有人愿意听你碎碎念也很浪漫</h1>
      </div>

      <div className="row central central-800">
        {content.stories.map((story) => (
          <div className="card col-lg-12" key={story.id}>
            <div className="little_texts">
              <Link href={`/page/${story.id}`}>
                <div className="top-title textOneHide">
                  {story.title}
                  <ChevronDownIcon />
                </div>
              </Link>
              <div className="info">
                <span>
                  <HeartIcon />
                  {story.author} <i>记录于</i> {story.date}
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
