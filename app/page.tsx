import Link from "next/link";

import Counter from "@/components/counter";
import content from "@/content/likegirl.json";

export default function HomePage() {
  return (
    <>
      <Counter startDate={content.site.startDate} />

      <div className="card-wrap">
        <div className="row central">
          {content.cards.map((card) => (
            <Link
              className="card col-lg-4"
              href={card.href}
              key={card.href}
            >
              <img src={card.icon} alt="" />
              <div className="text">
                <span>{card.title}</span>
                <p>{card.desc}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </>
  );
}
