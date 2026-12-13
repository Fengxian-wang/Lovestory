#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 13 张占位照片迁移到新的主相册 / 二级分类。

这个脚本只做一次。照片只移动，不复制；编号不变。
迁移后运行 tools/build_site.py，让台账和网站数据重新对齐。
"""

from __future__ import annotations

import json
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "01_照片库"
CATALOG_PATH = ROOT / "catalog.json"
REPORT_PATH = ROOT / "logs" / "template-migration.json"

MAPPING = {
    "P000001": ("02_今日礼成", "02_婚礼"),
    "P000002": ("02_今日礼成", "01_领证"),
    "P000003": ("02_今日礼成", "02_婚礼"),
    "P000004": ("02_今日礼成", "03_答谢宴"),
    "P000005": ("03_走走停停", "青岛"),
    "P000006": ("03_走走停停", "青岛"),
    "P000007": ("03_走走停停", "秦皇岛"),
    "P000008": ("04_柴米油盐", "02_好好吃饭"),
    "P000009": ("04_柴米油盐", "02_好好吃饭"),
    "P000010": ("04_柴米油盐", "03_寻常日子"),
    "P000011": ("04_柴米油盐", "01_一屋两人"),
    "P000012": ("02_今日礼成", "02_婚礼"),
    "P000013": ("03_走走停停", "威海"),
}

EMPTY_SECTIONS = [
    ("02_今日礼成", "01_领证"),
    ("02_今日礼成", "02_婚礼"),
    ("02_今日礼成", "03_答谢宴"),
    ("02_今日礼成", "04_孩子周岁"),
    ("03_走走停停", "青岛"),
    ("03_走走停停", "秦皇岛"),
    ("03_走走停停", "威海"),
    ("04_柴米油盐", "01_一屋两人"),
    ("04_柴米油盐", "02_好好吃饭"),
    ("04_柴米油盐", "03_寻常日子"),
]


def main() -> int:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    photos = {photo["id"]: photo for photo in catalog.get("photos", [])}
    report = []

    for primary, section in EMPTY_SECTIONS:
        (LIBRARY / primary / section).mkdir(parents=True, exist_ok=True)

    for photo_id, (primary, section) in MAPPING.items():
        entry = photos.get(photo_id)
        if not entry:
            report.append({"id": photo_id, "status": "missing-catalog"})
            continue
        source = ROOT / entry["path"]
        if not source.exists():
            report.append({"id": photo_id, "status": "missing-file", "path": entry["path"]})
            continue

        destination_dir = LIBRARY / primary / section
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination = destination_dir / source.name
        if destination.resolve() == source.resolve():
            report.append(
                {
                    "id": photo_id,
                    "status": "already-there",
                    "from": source.relative_to(ROOT).as_posix(),
                    "to": destination.relative_to(ROOT).as_posix(),
                }
            )
            continue
        if destination.exists():
            report.append(
                {
                    "id": photo_id,
                    "status": "target-exists",
                    "path": destination.relative_to(ROOT).as_posix(),
                }
            )
            continue

        shutil.move(str(source), str(destination))
        report.append(
            {
                "id": photo_id,
                "status": "moved",
                "from": source.relative_to(ROOT).as_posix(),
                "to": destination.relative_to(ROOT).as_posix(),
            }
        )

    # 清掉迁移后已经空掉的旧相册目录；非空就保留，避免误删。
    for old_folder in ("02_良辰吉日", "06_此心安处", "05_岁岁年年", "01_拾光而行"):
        folder = LIBRARY / old_folder
        if not folder.exists():
            continue
        try:
            folder.rmdir()
            report.append({"status": "removed-empty-folder", "path": old_folder})
        except OSError:
            report.append({"status": "kept-nonempty-folder", "path": old_folder})

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        json.dumps(
            {
                "migratedAt": datetime.now().isoformat(timespec="seconds"),
                "moves": report,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"报告：{REPORT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
