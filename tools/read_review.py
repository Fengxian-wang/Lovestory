#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 review/待写.md 里的说明写回 catalog.json，并重建网站数据。"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog.json"
REVIEW_PATH = ROOT / "review" / "待写.md"
BACKUP_DIR = ROOT / "02_备份"


def parse_review(text: str) -> dict[str, str]:
    sections = re.split(r"^##\s+(P\d{6})\s*$", text, flags=re.MULTILINE)
    result: dict[str, str] = {}
    # re.split 后：前言、ID、正文、ID、正文……
    for index in range(1, len(sections) - 1, 2):
        photo_id = sections[index]
        body = sections[index + 1]
        match = re.search(r"^说明\s*[：:]\s*(.*)$", body, flags=re.MULTILINE)
        if not match:
            continue
        first_line = match.group(1).strip()
        after = body[match.end() :]
        extra = []
        for line in after.splitlines():
            stripped = line.strip()
            if stripped.startswith("## "):
                break
            if stripped:
                extra.append(stripped)
        caption = "\n".join(([first_line] if first_line else []) + extra).strip()
        if caption:
            result[photo_id] = caption
    return result


def main() -> int:
    if not REVIEW_PATH.exists():
        raise SystemExit("review/待写.md 不存在，请先运行 tools/make_review.py")
    if not CATALOG_PATH.exists():
        raise SystemExit("catalog.json 不存在")

    captions = parse_review(REVIEW_PATH.read_text(encoding="utf-8"))
    if not captions:
        print("没有读到任何说明。请在“说明：”后面写 1—2 句。")
        return 1

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    by_id = {photo["id"]: photo for photo in catalog.get("photos", [])}
    updated = 0
    for photo_id, caption in captions.items():
        photo = by_id.get(photo_id)
        if not photo:
            print(f"[skip] {photo_id} 不在台账里")
            continue
        photo["caption"] = caption
        photo["status"] = "published"
        updated += 1
        print(f"[caption] {photo_id}: {caption.splitlines()[0]}")

    if not updated:
        print("没有可更新的照片。")
        return 1

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(CATALOG_PATH, BACKUP_DIR / f"catalog.before-review-{stamp}.json")
    CATALOG_PATH.write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"已写入 {updated} 条说明，重建网站数据……")
    subprocess.run(
        [sys.executable, str(ROOT / "tools" / "build_site.py")],
        check=True,
    )
    print("完成。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
