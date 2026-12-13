import content from "@/content/likegirl.json";
import { asset } from "@/lib/asset";

export default function SiteHero() {
  const { site } = content;

  return (
    <section className="bg-wrap">
      <div
        className="bg-img"
        style={{ backgroundImage: `url("${asset(site.heroImage)}")` }}
      >
        <div className="central central-800">
          <div className="middle">
            <div className="img-male">
              <img
                src={asset(site.boyAvatar)}
                alt={site.boyName}
                draggable={false}
              />
              <span>{site.boyName}</span>
            </div>
            <div className="love-icon">
              <img src={asset("/lg/like.svg")} alt="love" draggable={false} />
            </div>
            <div className="img-female">
              <img
                src={asset(site.girlAvatar)}
                alt={site.girlName}
                draggable={false}
              />
              <span>{site.girlName}</span>
            </div>
          </div>
        </div>

        <div className="bottom-hint">
          <div className="hint-text">向下滑动</div>
          <div className="hint-arrow">↓</div>
        </div>

        <svg
          className="waves"
          viewBox="0 24 150 28"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          <defs>
            <path
              id="gentle-wave"
              d="M-160 44c30 0 58-18 88-18s58 18 88 18 58-18 88-18 58 18 88 18v44h-352z"
            />
          </defs>
          <g className="parallax">
            <use href="#gentle-wave" x="48" y="0" fill="rgba(255,255,255,0.7)" />
            <use href="#gentle-wave" x="48" y="3" fill="rgba(255,255,255,0.5)" />
            <use href="#gentle-wave" x="48" y="5" fill="rgba(255,255,255,0.3)" />
            <use href="#gentle-wave" x="48" y="7" fill="#ffffff" />
          </g>
        </svg>
      </div>
    </section>
  );
}
