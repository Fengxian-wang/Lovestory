import type { Metadata } from "next";

import content from "@/content/likegirl.json";

export const metadata: Metadata = {
  title: `${content.site.title} — 礼物墙`,
};

export default function GiftsPage() {
  return (
    <>
      <h4 className="text-ce central">收到的每一份礼物都是满满的爱</h4>
      <div className="row central">
        {content.gifts.map((gift) => (
          <div className="img_card gift-card" key={gift.name}>
            <div className="love_img">
              <img src={gift.image} alt={gift.description} />
              <div className="words">
                <span className="gift-name">{gift.name}</span>
                <span className="gift-desc">{gift.description}</span>
                <i className="gift-date">Date: {gift.date}</i>
              </div>
            </div>
          </div>
        ))}
      </div>
    </>
  );
}
