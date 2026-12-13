import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { ChevronDownIcon, HeartIcon, InfoIcon } from "@/components/icons";
import content from "@/content/likegirl.json";

type Props = {
  params: Promise<{ id: string }>;
};

export const dynamicParams = false;

export function generateStaticParams() {
  return content.stories.map((story) => ({ id: story.id }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { id } = await params;
  const story = content.stories.find((item) => item.id === id);
  return {
    title: story
      ? `${content.site.title} — ${story.title}`
      : content.site.title,
  };
}

export default async function ArticlePage({ params }: Props) {
  const { id } = await params;
  const story = content.stories.find((item) => item.id === id);

  if (!story) {
    notFound();
  }

  return (
    <div className="central">
      <div className="row central central-800">
        <div className="card col-lg-12">
          <div className="little_texts">
            <div className="top-title f2">
              {story.title}
              <ChevronDownIcon />
            </div>
            <div className="info">
              <span>
                <HeartIcon />
                {story.author} <i>记录于</i> {story.date}
              </span>
            </div>
            <div className="line-top" />
            <div
              className="file"
              dangerouslySetInnerHTML={{ __html: story.content }}
            />
            <div className="line">
              <p>
                <InfoIcon />
                The content ends here.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
