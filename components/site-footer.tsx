import content from "@/content/likegirl.json";

export default function SiteFooter() {
  const { site } = content;
  return (
    <footer className="footer-warp">
      <div className="footer">
        <p>
          <img src="/lg/icp.svg" alt="" />
          <a
            href="https://beian.miit.gov.cn/"
            target="_blank"
            rel="noreferrer"
          >
            {site.icp}
          </a>
        </p>
        <p>{site.copyright}</p>
      </div>
    </footer>
  );
}
