#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地模拟：把一小批真实照片放进 00_Inbox，假装是刚从网盘下载的。"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(r"C:\Users\Administrator\Desktop\目的地\01_个人资产\照片")
INBOX = ROOT / "00_Inbox"

PHOTOS = {
    "02_良辰吉日": [
        SOURCE / "婚纱照_最终版" / "DSC05259.jpg",
        SOURCE / "婚纱照_最终版" / "DSC05277.jpg",
        SOURCE / "婚纱照_最终版" / "DSC05280.jpg",
        SOURCE / "答谢宴现场" / "精修" / "2026-12-05 152817.jpg",
    ],
    "03_走走停停": [
        SOURCE / "婚纱照_最终版" / "DSC05321.jpg",
        SOURCE / "婚纱照_最终版" / "DSC05325.jpg",
        SOURCE / "婚纱照_最终版" / "DSC05331.jpg",
    ],
    "04_柴米油盐": [
        SOURCE / "答谢宴现场" / "精修" / "2026-12-05 153407.jpg",
        SOURCE / "答谢宴现场" / "精修" / "2026-12-05 163827.jpg",
        SOURCE / "答谢宴现场" / "精修" / "2026-12-05 164411.jpg",
    ],
    "06_此心安处": [
        SOURCE / "婚纱照_最终版" / "DSC05264.jpg",
        SOURCE / "婚纱照_最终版" / "DSC05334.jpg",
    ],
}


def main() -> None:
    for album, files in PHOTOS.items():
        target_dir = INBOX / album
        target_dir.mkdir(parents=True, exist_ok=True)
        for source in files:
            if not source.exists():
                raise FileNotFoundError(source)
            target = target_dir / source.name
            shutil.copy2(source, target)
            print(f"[inbox] {source.name} -> {target.relative_to(ROOT)}")

    # 一张重复照片：验证“哈希是身份”，不会被编成第二张。
    duplicate_source = PHOTOS["02_良辰吉日"][0]
    shutil.copy2(duplicate_source, INBOX / "02_良辰吉日" / "DSC05259_copy.jpg")
    print("[inbox] 重复测试件 DSC05259_copy.jpg")

    # 临时文件：应被忽略。
    (INBOX / "02_良辰吉日" / "desktop.ini").write_text("ignore me", encoding="utf-8")
    print("[inbox] 临时文件 desktop.ini")


if __name__ == "__main__":
    main()
