import type { Metadata } from "next";

import content from "@/content/likegirl.json";

export const metadata: Metadata = {
  title: `${content.site.title} — 恋爱事件`,
};

export default function ListPage() {
  return (
    <div className="central">
      <div className="title">
        <h1>总有些惊奇的际遇 比方说当我遇见你</h1>
      </div>

      <div className="row central central-800">
        <div className="card col-lg-12">
          <div className="list_texts">
            <ul className="lovelist">
              {content.list.map((item) => (
                <li className="cike" key={item.text}>
                  <i className={`check${item.done ? " done" : ""}`}>
                    {item.done ? "✓" : ""}
                  </i>
                  <span className={item.done ? "" : "unfinished"}>
                    {item.text}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
