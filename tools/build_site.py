#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把照片库整理成网站数据。

这是本地闭环里的“执行者”：
- 扫描 00_Inbox 和 01_照片库；
- 用 SHA256 判断照片身份，重复照片进 _Duplicates；
- 给新照片分配永不重复的 P 编号；
- 把原图移动到对应相册文件夹；
- 生成网页用的压缩图和缩略图；
- 更新 catalog.json 和 content/photos.generated.json。

只移动，不复制原图；public/photos 里是网页用的派生图，不是原图。
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
INBOX = ROOT / "00_Inbox"
LIBRARY = ROOT / "01_照片库"
DUPLICATES = ROOT / "_Duplicates"
UNSUPPORTED = ROOT / "_Unsupported"
CORRUPT = ROOT / "_Corrupt"
PUBLIC_PHOTOS = ROOT / "public" / "photos"
THUMBS = PUBLIC_PHOTOS / "thumbs"
CATALOG_PATH = ROOT / "catalog.json"
SITE_DATA_PATH = ROOT / "content" / "photos.generated.json"

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
IMAGE_SUFFIXES = SUPPORTED | {".heic", ".heif"}

ALBUM_META = {
    "02_良辰吉日": {
        "key": "liangchen",
        "name": "良辰吉日",
        "subtitle": "那天，所有光都落在你身上",
    },
    "03_走走停停": {
        "key": "travel",
        "name": "走走停停",
        "subtitle": "去过的远方，都算回家",
    },
    "04_柴米油盐": {
        "key": "daily",
        "name": "柴米油盐",
        "subtitle": "平常日子，也值得被记住",
    },
    "06_此心安处": {
        "key": "home",
        "name": "此心安处",
        "subtitle": "有你在的地方，就是家",
    },
    "_待分类": {
        "key": "unsorted",
        "name": "待分类",
        "subtitle": "还没想好放在哪一页",
    },
}

# 演示用说明。真实使用时，用户在 review/*.md 里写，或直接在聊天里说。
DEMO_CAPTIONS = {
    "DSC05259.jpg": "那天风很大，你说话的时候，大家都在笑。",
    "DSC05277.jpg": "雪山脚下，终于等到这一天。",
    "DSC05321.jpg": "说好一起去看很远的地方。",
    "2026-12-05 152817.jpg": "灯光亮起来的时候，像一场很长的梦。",
    "2026-12-05 163827.jpg": "忙乱里，还是有人记得给我们拍照。",
    "DSC05334.jpg": "你紧张得一直整理领结。",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def image_date(path: Path) -> str:
    try:
        with Image.open(path) as image:
            exif = image.getexif()
            raw = exif.get(36867) or exif.get(306)
        if raw:
            return datetime.strptime(str(raw).strip(), "%Y:%m:%d %H:%M:%S").strftime("%Y-%m-%d")
    except Exception:
        pass
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")


def make_derivatives(source: Path, photo_id: str) -> tuple[int, int]:
    PUBLIC_PHOTOS.mkdir(parents=True, exist_ok=True)
    THUMBS.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        width, height = image.size

        large = image.copy()
        large.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
        large.save(
            PUBLIC_PHOTOS / f"{photo_id}.jpg",
            "JPEG",
            quality=86,
            optimize=True,
            progressive=True,
        )

        thumb = image.copy()
        thumb.thumbnail((720, 720), Image.Resampling.LANCZOS)
        thumb.save(
            THUMBS / f"{photo_id}.jpg",
            "JPEG",
            quality=82,
            optimize=True,
            progressive=True,
        )
    return width, height


def album_meta(folder: str) -> dict:
    if folder in ALBUM_META:
        return dict(ALBUM_META[folder])
    display = re.sub(r"^\d+_", "", folder)
    key = "album-" + hashlib.sha1(folder.encode("utf-8")).hexdigest()[:8]
    return {"key": key, "name": display, "subtitle": "新的一页"}


def detect_folder(path: Path) -> str:
    try:
        rel = path.relative_to(INBOX)
        if len(rel.parts) >= 2:
            return rel.parts[0]
        return "_待分类"
    except ValueError:
        pass
    try:
        rel = path.relative_to(LIBRARY)
        if len(rel.parts) >= 2:
            return rel.parts[0]
        return "_待分类"
    except ValueError:
        return "_待分类"


def is_inside(path: Path, base: Path) -> bool:
    try:
        path.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def display_name(folder: str) -> str:
    return re.sub(r"^\d+_", "", folder)


def is_virtual_folder(folder: str) -> bool:
    return display_name(folder) in {"拾光而行", "岁岁年年"}


def active_status(photo: dict) -> str:
    return "published" if (photo.get("caption") or "").strip() else "numbered"


def unique_target(directory: Path, filename: str) -> Path:
    target = directory / filename
    if not target.exists():
        return target
    stamp = datetime.now().strftime("%H%M%S")
    return directory / f"{target.stem}-{stamp}{target.suffix}"


def canonical_target(source: Path, photo_id: str, folder: str) -> Path:
    directory = LIBRARY / folder
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{photo_id}{source.suffix.lower()}"
    if target.resolve() == source.resolve():
        return source
    if target.exists():
        target = unique_target(
            directory,
            f"{photo_id}-{datetime.now():%H%M%S}{source.suffix.lower()}",
        )
    return target


def move_file(source: Path, target: Path) -> Path:
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() == target.resolve():
        return source
    if target.exists():
        target = unique_target(target.parent, target.name)
    shutil.move(str(source), str(target))
    return target


def move_to_bucket(
    source: Path,
    bucket: Path,
    prefix: str = "",
    original_name: str = "",
) -> Path:
    bucket.mkdir(parents=True, exist_ok=True)
    name = f"{prefix}__{original_name or source.name}" if prefix else (original_name or source.name)
    target = bucket / name
    if target.exists():
        target = unique_target(
            bucket,
            f"{source.stem}-{datetime.now():%H%M%S}{source.suffix}",
        )
    shutil.move(str(source), str(target))
    return target


def ensure_derivatives(
    source: Path,
    photo_id: str,
    width: int = 0,
    height: int = 0,
) -> tuple[int, int]:
    large = PUBLIC_PHOTOS / f"{photo_id}.jpg"
    thumb = THUMBS / f"{photo_id}.jpg"
    if large.exists() and thumb.exists() and width and height:
        return width, height
    return make_derivatives(source, photo_id)


def iter_candidates() -> list[Path]:
    found: list[Path] = []
    for base in (INBOX, LIBRARY):
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if path.name.startswith(".") or path.name.startswith("~$"):
                continue
            if path.suffix.lower() not in IMAGE_SUFFIXES:
                continue
            found.append(path)
    return sorted(found, key=lambda p: str(p).lower())


def load_catalog() -> dict:
    if CATALOG_PATH.exists():
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return {"version": 1, "nextId": 1, "albums": [], "photos": []}


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    for folder in (INBOX, LIBRARY, DUPLICATES, UNSUPPORTED, CORRUPT, PUBLIC_PHOTOS, THUMBS):
        folder.mkdir(parents=True, exist_ok=True)

    preferred = ["02_良辰吉日", "03_走走停停", "04_柴米油盐", "06_此心安处"]
    for folder in preferred:
        (LIBRARY / folder).mkdir(parents=True, exist_ok=True)

    catalog = load_catalog()
    photos: list[dict] = catalog.setdefault("photos", [])

    max_id = 0
    for photo in photos:
        match = re.fullmatch(r"P(\d{6})", str(photo.get("id", "")))
        if match:
            max_id = max(max_id, int(match.group(1)))
    next_id = max(int(catalog.get("nextId", 1)), max_id + 1)

    by_hash: dict[str, dict] = {}
    for photo in photos:
        digest = photo.get("sha256")
        if digest and digest not in by_hash:
            by_hash[digest] = photo
    by_path: dict[str, dict] = {}
    for photo in photos:
        rel = photo.get("path")
        if rel:
            by_path[str((ROOT / rel).resolve())] = photo

    added = 0
    duplicates = 0
    skipped = 0
    unsupported = 0
    restored = 0
    corrupt = 0

    for source in iter_candidates():
        suffix = source.suffix.lower()
        if suffix not in SUPPORTED:
            target = move_to_bucket(source, UNSUPPORTED)
            print(f"[unsupported] {source} -> {target}")
            unsupported += 1
            continue

        digest = sha256_file(source)
        source_abs = source.resolve()

        # 同一个路径被换成了另一张图：旧记录标记 missing，新图重新编号。
        same_path = by_path.get(str(source_abs))
        if same_path and same_path.get("sha256") and same_path["sha256"] != digest:
            old_sha = same_path["sha256"]
            same_path["status"] = "missing"
            if by_hash.get(old_sha) is same_path:
                by_hash.pop(old_sha, None)
            by_path.pop(str(source_abs), None)
            print(f"[replaced] {same_path['id']} 原文件已不在，按新照片处理")
            same_path = None

        existing = by_hash.get(digest)

        if existing:
            old_rel = existing.get("path", "")
            old_abs = (ROOT / old_rel).resolve() if old_rel else None

            # 还在原位置：只可能在补派生图，或从 missing 恢复。
            if old_abs and old_abs == source_abs:
                if existing.get("status") == "missing":
                    existing["status"] = active_status(existing)
                    print(f"[restored] {existing['id']} 回到原位置")
                    restored += 1
                width, height = ensure_derivatives(
                    source,
                    existing["id"],
                    int(existing.get("width", 0)),
                    int(existing.get("height", 0)),
                )
                existing["width"] = width
                existing["height"] = height
                skipped += 1
                continue

            # 原位置不在了：这是移动、改名，或删掉后重新放回。
            if old_abs is None or not old_abs.exists():
                if is_inside(source, INBOX):
                    folder = detect_folder(source)
                    if folder == "_待分类":
                        folder = existing.get("folder") or folder
                else:
                    folder = detect_folder(source)
                    if folder == "_待分类":
                        folder = existing.get("folder") or folder

                meta = album_meta(folder)
                target = move_file(
                    source,
                    canonical_target(source, existing["id"], folder),
                )
                if old_abs:
                    by_path.pop(str(old_abs), None)
                existing["path"] = target.relative_to(ROOT).as_posix()
                existing["folder"] = folder
                existing["albumKey"] = meta["key"]
                existing["album"] = meta["name"]
                existing["date"] = image_date(target)
                width, height = ensure_derivatives(
                    target,
                    existing["id"],
                    int(existing.get("width", 0)),
                    int(existing.get("height", 0)),
                )
                existing["width"] = width
                existing["height"] = height
                existing["status"] = active_status(existing)
                by_path[str(target.resolve())] = existing
                print(
                    f"[moved] {existing['id']} {old_rel} -> "
                    f"{existing['path']} ({existing['album']})"
                )
                restored += 1
                continue

            # 原文件还在，另一处又出现同哈希：这是复制件。
            target = move_to_bucket(source, DUPLICATES, existing["id"])
            print(f"[duplicate] {source.name} -> {target.name} (same as {existing['id']})")
            duplicates += 1
            continue

        # 全新照片：分配编号，移动进照片库。
        photo_id = f"P{next_id:06d}"
        next_id += 1
        folder = detect_folder(source)
        meta = album_meta(folder)
        target = move_file(
            source,
            canonical_target(source, photo_id, folder),
        )

        try:
            width, height = make_derivatives(target, photo_id)
        except Exception as exc:
            # 打不开的图片移到 _Corrupt，保留原文件名，不写进台账。
            target = move_to_bucket(target, CORRUPT, photo_id, source.name)
            print(f"[corrupt] {photo_id}: {exc} -> {target}")
            corrupt += 1
            continue

        rel = target.relative_to(ROOT).as_posix()
        caption = DEMO_CAPTIONS.get(source.name, "")
        entry = {
            "id": photo_id,
            "sha256": digest,
            "path": rel,
            "originalName": source.name,
            "albumKey": meta["key"],
            "album": meta["name"],
            "folder": folder,
            "date": image_date(target),
            "caption": caption,
            "width": width,
            "height": height,
            "status": "published" if caption else "numbered",
            "addedAt": datetime.now().isoformat(timespec="seconds"),
        }
        photos.append(entry)
        by_hash[digest] = entry
        by_path[str(target.resolve())] = entry
        added += 1
        print(f"[added] {photo_id} {source.name} -> {rel}")

    # 按磁盘现状收口：文件不在了标 missing，回来了恢复。
    current_paths = {path.resolve() for path in iter_candidates()}
    for entry in photos:
        old_rel = entry.get("path")
        if not old_rel:
            continue
        old_abs = (ROOT / old_rel).resolve()
        if old_abs in current_paths:
            if entry.get("status") == "missing":
                entry["status"] = active_status(entry)
                print(f"[restored] {entry['id']} 文件回到台账路径")
                restored += 1
        elif entry.get("status") != "missing":
            entry["status"] = "missing"
            print(f"[missing] {entry['id']} {old_rel}")

    catalog["version"] = 1
    catalog["nextId"] = next_id
    catalog["photos"] = sorted(photos, key=lambda p: (p.get("date", ""), p.get("id", "")))

    # 相册定义：6 张固定卡在前，新文件夹接在后面。
    # 新文件夹即使暂时是空的，也会先出现一张空相册页。
    folders: list[str] = [folder for folder in preferred if (LIBRARY / folder).exists()]
    extra_folders = []
    for directory in LIBRARY.iterdir():
        if not directory.is_dir():
            continue
        name = directory.name
        if name.startswith(".") or name in folders or name == "_待分类":
            continue
        if is_virtual_folder(name):
            continue
        extra_folders.append(name)
    folders.extend(sorted(extra_folders, key=lambda value: value.lower()))
    if any(
        entry.get("folder") == "_待分类" and entry.get("status") != "missing"
        for entry in photos
    ):
        folders.append("_待分类")

    album_defs = []
    for folder in folders:
        meta = album_meta(folder)
        album_defs.append(
            {
                "key": meta["key"],
                "name": meta["name"],
                "subtitle": meta["subtitle"],
                "kind": "folder",
                "folder": folder,
            }
        )
    catalog["albums"] = album_defs

    save_json(CATALOG_PATH, catalog)

    # 生成网站数据：只包含已发布/已编号的照片，缺文件的不展示。
    visible = [
        p for p in catalog["photos"]
        if p.get("status") != "missing" and (ROOT / p.get("path", "")).exists()
    ]
    visible.sort(key=lambda p: (p.get("date", ""), p.get("id", "")))

    def public_src(photo: dict) -> str:
        return f"/photos/{photo['id']}.jpg"

    def public_thumb(photo: dict) -> str:
        return f"/photos/thumbs/{photo['id']}.jpg"

    site_photos = [
        {
            "id": p["id"],
            "src": public_src(p),
            "thumb": public_thumb(p),
            "albumKey": p.get("albumKey", ""),
            "album": p.get("album", ""),
            "date": p.get("date", ""),
            "caption": p.get("caption", ""),
            "width": int(p.get("width", 0)),
            "height": int(p.get("height", 0)),
        }
        for p in visible
    ]

    middle = visible[len(visible) // 2] if visible else None

    albums = [
        {
            "key": "all",
            "name": "拾光而行",
            "subtitle": "所有照片，按时间收好",
            "kind": "virtual",
            "count": len(site_photos),
            "cover": public_src(visible[0]) if visible else "/lg/photos/photo-1.jpg",
        }
    ]
    for definition in album_defs:
        album_photos = [p for p in visible if p.get("albumKey") == definition["key"]]
        cover = public_src(album_photos[-1]) if album_photos else "/lg/photos/photo-1.jpg"
        albums.append(
            {
                **definition,
                "count": len(album_photos),
                "cover": cover,
            }
        )
    # 岁岁年年放在“此心安处”之前，保持 6 张主卡的顺序。
    timeline = {
        "key": "timeline",
        "name": "岁岁年年",
        "subtitle": "一年一年，慢慢走过",
        "kind": "virtual",
        "count": len(site_photos),
        "cover": public_src(middle) if middle else "/lg/photos/photo-2.jpg",
    }
    insert_at = next((i for i, a in enumerate(albums) if a["key"] == "home"), len(albums))
    albums.insert(insert_at, timeline)

    site_data = {
        "generatedAt": datetime.now().isoformat(timespec="seconds"),
        "albums": albums,
        "photos": site_photos,
    }
    save_json(SITE_DATA_PATH, site_data)

    print(
        f"完成：新增 {added}，重复 {duplicates}，跳过 {skipped}，"
        f"不支持 {unsupported}，损坏 {corrupt}，恢复/移动 {restored}；"
        f"照片总数 {len(site_photos)}。"
    )
    print(f"网站数据：{SITE_DATA_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
