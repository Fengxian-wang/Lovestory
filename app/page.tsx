import AlbumGrid from "@/components/album-grid";
import Counter from "@/components/counter";
import SiteHero from "@/components/site-hero";
import content from "@/content/likegirl.json";
import { photoData } from "@/lib/photo-data";

export default function HomePage() {
  return (
    <>
      <SiteHero />
      <Counter startDate={content.site.startDate} />

      <section className="home-intro">
        <p className="eyebrow">OUR PHOTO ALBUM</p>
        <h2>把日子，一页一页收好</h2>
        <p>
          婚礼、旅行、平常的一顿饭，和那些说不清为什么想留下来的瞬间。
        </p>
      </section>

      <AlbumGrid albums={photoData.albums} />

      <p className="home-note">
        照片从共同文件夹里来，整理好之后，才会出现在这里。
      </p>
    </>
  );
}
