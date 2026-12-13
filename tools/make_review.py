#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成一批待写说明的照片清单。

只读 catalog，不移动照片。用户在 review/待写.md 里写，或直接在聊天里说，
再由 read_review.py 写回 catalog。
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog.json"
REVIEW_DIR = ROOT / "review"
LATEST = REVIEW_DIR / "待写.md"


def main() -> int:
    if not CATALOG_PATH.exists():
        raise SystemExit("catalog.json 不存在，请先运行 tools/build_site.py")

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    photos = [
        photo
        for photo in catalog.get("photos", [])
        if photo.get("status") != "missing"
        and not (photo.get("caption") or "").strip()
        and (ROOT / photo.get("path", "")).exists()
    ]
    photos.sort(key=lambda p: (p.get("date", ""), p.get("id", "")))
    batch = photos[:20]

    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    if not batch:
        LATEST.write_text(
            "# 照片说明\n\n这一轮没有需要补说明的照片。\n",
            encoding="utf-8",
        )
        print("没有需要补说明的照片。")
        return 0

    lines = [
        "# 照片说明",
        "",
        f"这一批 {len(batch)} 张。每张下面写 1—2 句，不想写就留空。",
        "写完保存，然后运行 `py -3 tools/read_review.py`。",
        "",
    ]
    for photo in batch:
        thumb = f"../public/photos/thumbs/{photo['id']}.jpg"
        original = f"../{photo['path']}"
        lines.extend(
            [
                f"## {photo['id']}",
                "",
                f"- 相册：{photo.get('album', '')}",
                f"- 分类：{photo.get('section', '')}",
                f"- 日期：{photo.get('date', '')}",
                f"- 缩略图：{thumb}",
                f"- 原图：{original}",
                "",
                "说明：",
                "",
                "",
            ]
        )

    text = "\n".join(lines).rstrip() + "\n"
    LATEST.write_text(text, encoding="utf-8")
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    batch_path = REVIEW_DIR / f"{stamp}.md"
    batch_path.write_text(text, encoding="utf-8")
    print(f"已生成：{LATEST}")
    print(f"本批 {len(batch)} 张，另存一份：{batch_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
