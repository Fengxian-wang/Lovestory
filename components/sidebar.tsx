"use client";

import type { MouseEvent } from "react";

export default function Sidebar() {
  const scrollTop = (event: MouseEvent<HTMLAnchorElement>) => {
    event.preventDefault();
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <aside className="lg-sidebar" aria-label="快捷导航">
      <ul>
        <li>
          <a
            className="lg-sidebar-item"
            href="#top"
            title="返回顶部"
            aria-label="返回顶部"
            onClick={scrollTop}
          >
            <svg
              className="lg-sidebar-icon"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path d="M12 4 4 12h5v8h6v-8h5z" />
            </svg>
          </a>
        </li>
        <li>
          <a
            className="lg-sidebar-item"
            href="/"
            title="回到首页"
            aria-label="回到首页"
          >
            <svg
              className="lg-sidebar-icon"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path d="M12 3 2.5 11.5h3.5V21h5v-6h2v6h5v-9.5H21z" />
            </svg>
          </a>
        </li>
        <li>
          <a
            className="lg-sidebar-item"
            href="https://github.com/Cleanwn/LikeGirl"
            target="_blank"
            rel="noreferrer"
            title="GitHub"
            aria-label="GitHub"
          >
            <svg
              className="lg-sidebar-icon"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path d="M12 .5C5.73.5.5 5.73.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56 0-.28-.01-1.02-.02-2-3.2.7-3.88-1.54-3.88-1.54-.53-1.34-1.3-1.7-1.3-1.7-1.06-.72.08-.71.08-.71 1.17.08 1.78 1.2 1.78 1.2 1.04 1.78 2.73 1.27 3.4.97.11-.75.41-1.27.74-1.56-2.55-.29-5.23-1.28-5.23-5.7 0-1.26.45-2.29 1.19-3.1-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11.1 11.1 0 0 1 5.8 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.84 1.19 3.1 0 4.43-2.69 5.41-5.25 5.69.42.36.79 1.08.79 2.18 0 1.57-.01 2.84-.01 3.23 0 .31.21.67.8.56A11.51 11.51 0 0 0 23.5 12C23.5 5.73 18.27.5 12 .5z" />
            </svg>
          </a>
        </li>
      </ul>
    </aside>
  );
}
