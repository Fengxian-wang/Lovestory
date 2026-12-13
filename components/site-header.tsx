"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

type Props = {
  title: string;
  tagline: string;
};

export default function SiteHeader({ title, tagline }: Props) {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 500);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <header className={`header-wrap${scrolled ? " is-scrolled" : ""}`}>
      <div className="header">
        <div className="logo">
          <h1>
            <Link className="alogo" href="/" aria-label={title}>{title}</Link>
          </h1>
        </div>
        <div className="word">
          <span className="wenan">{tagline}</span>
        </div>
      </div>
    </header>
  );
}
