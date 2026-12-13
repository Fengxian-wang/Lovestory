import content from "@/content/likegirl.json";
import { asset } from "@/lib/asset";

export default function SiteFooter() {
  const { site } = content;
  return (
    <footer className="footer-warp">
      <div className="footer">
        {site.icp ? (
          <p>
            <img src={asset("/lg/icp.svg")} alt="" />
            <a
              href="https://beian.miit.gov.cn/"
              target="_blank"
              rel="noreferrer"
            >
              {site.icp}
            </a>
          </p>
        ) : null}
        <p>{site.copyright}</p>
      </div>
    </footer>
  );
}
