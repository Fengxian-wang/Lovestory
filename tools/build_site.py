#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把照片库整理成网站数据。

结构：
- 拾光而行：全部照片，按年/月（虚拟图库）
- 今日礼成：领证 / 婚礼 / 答谢宴 / 孩子周岁（主相册 + 场景）
- 走走停停：城市（主相册 + 地点）
- 柴米油盐：一屋两人 / 好好吃饭 / 寻常日子（主相册 + 主题）
- 岁岁年年：家人、朋友、大团圆（合集，不搬照片）
- 此心安处：关于我们的故事（不搬照片）

只移动原图，不复制；public/photos 里是网页用的派生图。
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
COLLECTIONS_PATH = ROOT / "content" / "collections.json"
ABOUT_PATH = ROOT / "content" / "about.json"

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
IMAGE_SUFFIXES = SUPPORTED | {".heic", ".heif"}

PRIMARY_FOLDERS = ["02_今日礼成", "03_走走停停", "04_柴米油盐"]

ALBUM_META = {
    "02_今日礼成": {
        "key": "today",
        "name": "今日礼成",
        "subtitle": "那些重要的日子",
    },
    "03_走走停停": {
        "key": "travel",
        "name": "走走停停",
        "subtitle": "去过的城市，慢慢收好",
    },
    "04_柴米油盐": {
        "key": "daily",
        "name": "柴米油盐",
        "subtitle": "平常日子，也值得记住",
    },
    "_待分类": {
        "key": "unsorted",
        "name": "待分类",
        "subtitle": "还没放进具体相册",
    },
}

# 固定二级分类。空文件夹也会在网页上保留一张空卡。
FIXED_SECTIONS = {
    "02_今日礼成": [
        ("01_领证", "lingzheng", "领证", "一张纸，把两个人写进同一页。"),
        ("02_婚礼", "hunli", "婚礼", "那天，所有光都落在你身上。"),
        ("03_答谢宴", "xieyan", "答谢宴", "谢谢你们来，见证我们的日子。"),
        ("04_孩子周岁", "zhousui", "孩子周岁", "又长大了一岁。"),
    ],
    "04_柴米油盐": [
        ("01_一屋两人", "yiwuliangren", "一屋两人", "家里有灯，有人等你。"),
        ("02_好好吃饭", "haohaochifan", "好好吃饭", "一日三餐，慢慢吃。"),
        ("03_寻常日子", "xunchangrizi", "寻常日子", "没有大事，也值得记下。"),
    ],
}

DEFAULT_COLLECTIONS = {
    "categories": [
        {"key": "family", "name": "亲爱的家人", "subtitle": "父母、双方父母、家里人"},
        {"key": "friends", "name": "老友记", "subtitle": "朋友、同学、多年老友"},
        {"key": "together", "name": "大团圆", "subtitle": "人齐了，坐满一桌"},
    ],
    "photos": {},
}

TRAVEL_SECTION_ORDER = ["青岛", "秦皇岛", "威海"]

DEFAULT_ABOUT = {
    "title": "此心安处",
    "subtitle": "关于我们，慢慢写。",
    "photos": [],
    "chapters": [],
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


def display_name(folder: str) -> str:
    name = re.sub(r"^\d+_", "", folder)
    name = re.sub(r"^\d{4}-\d{2}(-\d{2})?_", "", name)
    return name or folder


def is_inside(path: Path, base: Path) -> bool:
    try:
        path.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def detect_scope(path: Path) -> tuple[str, str]:
    """返回（主相册文件夹，二级文件夹）。没有二级时 section 为空。"""
    for base in (INBOX, LIBRARY):
        try:
            rel = path.relative_to(base)
        except ValueError:
            continue
        parts = rel.parts
        if len(parts) >= 3:
            return parts[0], parts[1]
        if len(parts) == 2:
            return parts[0], ""
        return "_待分类", ""
    return "_待分类", ""


def album_meta(folder: str) -> dict:
    if folder in ALBUM_META:
        return dict(ALBUM_META[folder])
    return {
        "key": "album-" + hashlib.sha1(folder.encode("utf-8")).hexdigest()[:8],
        "name": display_name(folder),
        "subtitle": "新的一页",
    }


def read_section_note(primary: str, section: str) -> str:
    note = LIBRARY / primary / section / "说明.txt"
    if not note.exists():
        return ""
    for line in note.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line:
            return line
    return ""


def section_meta(primary: str, section: str) -> dict:
    if not section:
        return {
            "key": "unsorted",
            "name": "未分组",
            "subtitle": "还没放进具体场景、地点或主题",
        }

    for folder, key, name, subtitle in FIXED_SECTIONS.get(primary, []):
        if section == folder:
            return {"key": key, "name": name, "subtitle": subtitle}

    name = display_name(section)
    suffix = hashlib.sha1(section.encode("utf-8")).hexdigest()[:8]
    if primary == "03_走走停停":
        note = read_section_note(primary, section)
        return {
            "key": f"city-{suffix}",
            "name": name,
            "subtitle": note or "去过的城市，慢慢收好。",
        }
    note = read_section_note(primary, section)
    return {
        "key": f"section-{suffix}",
        "name": name,
        "subtitle": note or "新的一页",
    }


def folder_for(primary: str, section: str) -> str:
    return f"{primary}/{section}" if section else primary


def entry_scope(entry: dict) -> tuple[str, str]:
    primary = entry.get("primaryFolder")
    section = entry.get("sectionFolder")
    if primary is not None:
        return primary, section or ""
    folder = entry.get("folder", "")
    if "/" in folder:
        left, right = folder.split("/", 1)
        return left, right
    return folder, ""


def active_status(photo: dict) -> str:
    return "published" if (photo.get("caption") or "").strip() else "numbered"


def unique_target(directory: Path, filename: str) -> Path:
    target = directory / filename
    if not target.exists():
        return target
    stamp = datetime.now().strftime("%H%M%S")
    return directory / f"{target.stem}-{stamp}{target.suffix}"


def canonical_target(source: Path, photo_id: str, primary: str, section: str) -> Path:
    directory = LIBRARY / primary / section if section else LIBRARY / primary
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


def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return json.loads(json.dumps(default))
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[warn] 读取 {path.name} 失败，使用默认值：{exc}")
        return json.loads(json.dumps(default))


def load_catalog() -> dict:
    return load_json(CATALOG_PATH, {"version": 1, "nextId": 1, "albums": [], "photos": []})


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    for folder in (INBOX, LIBRARY, DUPLICATES, UNSUPPORTED, CORRUPT, PUBLIC_PHOTOS, THUMBS):
        folder.mkdir(parents=True, exist_ok=True)

    for primary in PRIMARY_FOLDERS:
        (LIBRARY / primary).mkdir(parents=True, exist_ok=True)
    for primary, definitions in FIXED_SECTIONS.items():
        for section_folder, _, _, _ in definitions:
            (LIBRARY / primary / section_folder).mkdir(parents=True, exist_ok=True)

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

            # 原位置不在了：移动、改名，或删掉后重新放回。
            if old_abs is None or not old_abs.exists():
                primary, section = detect_scope(source)
                old_primary, old_section = entry_scope(existing)

                if primary == "_待分类":
                    primary, section = old_primary or primary, old_section or section
                elif section == "" and old_section:
                    section = old_section

                meta = album_meta(primary)
                sec = section_meta(primary, section)
                target = move_file(
                    source,
                    canonical_target(source, existing["id"], primary, section),
                )
                if old_abs:
                    by_path.pop(str(old_abs), None)

                existing["primaryFolder"] = primary
                existing["sectionFolder"] = section
                existing["folder"] = folder_for(primary, section)
                existing["path"] = target.relative_to(ROOT).as_posix()
                existing["albumKey"] = meta["key"]
                existing["album"] = meta["name"]
                existing["sectionKey"] = sec["key"]
                existing["section"] = sec["name"]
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
                    f"{existing['path']} ({existing['album']} / {existing['section']})"
                )
                restored += 1
                continue

            target = move_to_bucket(source, DUPLICATES, existing["id"])
            print(f"[duplicate] {source.name} -> {target.name} (same as {existing['id']})")
            duplicates += 1
            continue

        # 全新照片
        photo_id = f"P{next_id:06d}"
        next_id += 1
        primary, section = detect_scope(source)
        meta = album_meta(primary)
        sec = section_meta(primary, section)
        target = move_file(
            source,
            canonical_target(source, photo_id, primary, section),
        )

        try:
            width, height = make_derivatives(target, photo_id)
        except Exception as exc:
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
            "primaryFolder": primary,
            "sectionFolder": section,
            "folder": folder_for(primary, section),
            "albumKey": meta["key"],
            "album": meta["name"],
            "sectionKey": sec["key"],
            "section": sec["name"],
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

    # 按磁盘现状收口。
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

    # 老台账没有 section 字段的，补一次。
    for entry in photos:
        primary, section = entry_scope(entry)
        meta = album_meta(primary)
        sec = section_meta(primary, section)
        entry["primaryFolder"] = primary
        entry["sectionFolder"] = section
        entry["folder"] = folder_for(primary, section)
        entry["albumKey"] = meta["key"]
        entry["album"] = meta["name"]
        entry["sectionKey"] = sec["key"]
        entry["section"] = sec["name"]

    catalog["version"] = 1
    catalog["nextId"] = next_id
    catalog["photos"] = sorted(photos, key=lambda p: (p.get("date", ""), p.get("id", "")))
    catalog["albums"] = [
        {
            "key": album_meta(folder)["key"],
            "name": album_meta(folder)["name"],
            "subtitle": album_meta(folder)["subtitle"],
            "folder": folder,
        }
        for folder in PRIMARY_FOLDERS
        if (LIBRARY / folder).exists()
    ]
    save_json(CATALOG_PATH, catalog)

    # 可见照片
    visible = [
        p for p in catalog["photos"]
        if p.get("status") != "missing" and (ROOT / p.get("path", "")).exists()
    ]
    visible.sort(key=lambda p: (p.get("date", ""), p.get("id", "")))
    by_id = {p["id"]: p for p in visible}

    def public_src(photo: dict) -> str:
        return f"/photos/{photo['id']}.jpg"

    def public_thumb(photo: dict) -> str:
        return f"/photos/thumbs/{photo['id']}.jpg"

    collections = load_json(COLLECTIONS_PATH, DEFAULT_COLLECTIONS)
    categories = collections.get("categories") or DEFAULT_COLLECTIONS["categories"]
    collection_ids = collections.get("photos") or {}
    collection_map: dict[str, list[str]] = {}
    valid_category_keys = {item["key"] for item in categories}
    for category_key, ids in collection_ids.items():
        if category_key not in valid_category_keys:
            continue
        for photo_id in ids:
            if photo_id in by_id:
                collection_map.setdefault(photo_id, []).append(category_key)

    about = load_json(ABOUT_PATH, DEFAULT_ABOUT)
    story_photo_ids = [photo_id for photo_id in about.get("photos", []) if photo_id in by_id]
    if not story_photo_ids:
        story_photo_ids = [p["id"] for p in visible[-2:]]
    story_photos = [by_id[photo_id] for photo_id in story_photo_ids[:2]]

    site_photos = [
        {
            "id": p["id"],
            "src": public_src(p),
            "thumb": public_thumb(p),
            "albumKey": p.get("albumKey", ""),
            "album": p.get("album", ""),
            "sectionKey": p.get("sectionKey", ""),
            "section": p.get("section", ""),
            "folder": p.get("folder", ""),
            "date": p.get("date", ""),
            "caption": p.get("caption", ""),
            "width": int(p.get("width", 0)),
            "height": int(p.get("height", 0)),
            "collections": collection_map.get(p["id"], []),
        }
        for p in visible
    ]
    site_by_id = {p["id"]: p for p in site_photos}

    def date_range(items: list[dict]) -> str:
        dates = sorted({item.get("date", "") for item in items if item.get("date")})
        if not dates:
            return ""
        if len(dates) == 1:
            return dates[0].replace("-", ".")
        return f"{dates[0].replace('-', '.')} — {dates[-1].replace('-', '.')}"

    def cover_of(items: list[dict]) -> str:
        return public_thumb(items[0]) if items else "/lg/photos/photo-1.jpg"

    sections: list[dict] = []
    primary_sections: dict[str, list[dict]] = {}

    for primary in PRIMARY_FOLDERS:
        meta = album_meta(primary)
        section_folders: list[str] = []
        fixed = FIXED_SECTIONS.get(primary, [])

        if fixed:
            section_folders.extend(folder for folder, _, _, _ in fixed)
        if (LIBRARY / primary).exists():
            for child in sorted((LIBRARY / primary).iterdir(), key=lambda p: p.name.lower()):
                if child.is_dir() and child.name not in section_folders:
                    if child.name.startswith("."):
                        continue
                    section_folders.append(child.name)

        if primary == "03_走走停停":
            section_folders.sort(
                key=lambda folder: (
                    TRAVEL_SECTION_ORDER.index(folder)
                    if folder in TRAVEL_SECTION_ORDER
                    else len(TRAVEL_SECTION_ORDER),
                    folder,
                )
            )

        built: list[dict] = []
        for section_folder in section_folders:
            sec = section_meta(primary, section_folder)
            items = [
                p for p in site_photos
                if p["albumKey"] == meta["key"] and p["sectionKey"] == sec["key"]
            ]
            items.sort(key=lambda p: (p.get("date", ""), p.get("id", "")))
            built.append(
                {
                    "albumKey": meta["key"],
                    "key": sec["key"],
                    "name": sec["name"],
                    "subtitle": sec["subtitle"],
                    "kind": "folder",
                    "folder": folder_for(primary, section_folder),
                    "count": len(items),
                    "countLabel": f"{len(items)} 张",
                    "cover": cover_of(items),
                    "dateRange": date_range(items),
                }
            )
        primary_sections[meta["key"]] = built
        sections.extend(built)

        # 直接丢在主相册根目录、没进二级文件夹的照片，也要有一张“未分组”卡，
        # 不能只在“拾光而行”里看得到。
        unsorted_items = [
            p for p in site_photos
            if p["albumKey"] == meta["key"] and p["sectionKey"] == "unsorted"
        ]
        if unsorted_items:
            sec = section_meta(primary, "")
            built.append(
                {
                    "albumKey": meta["key"],
                    "key": sec["key"],
                    "name": sec["name"],
                    "subtitle": sec["subtitle"],
                    "kind": "folder",
                    "folder": primary,
                    "count": len(unsorted_items),
                    "countLabel": f"{len(unsorted_items)} 张",
                    "cover": cover_of(unsorted_items),
                    "dateRange": date_range(unsorted_items),
                }
            )
            sections.append(built[-1])
            primary_sections[meta["key"]] = built

    # 岁岁年年：合集，不建照片文件夹。
    years_sections: list[dict] = []
    years_photo_ids: set[str] = set()
    for category in categories:
        items = [
            p for p in site_photos
            if category["key"] in p.get("collections", [])
        ]
        items.sort(key=lambda p: (p.get("date", ""), p.get("id", "")))
        years_photo_ids.update(p["id"] for p in items)
        years_sections.append(
            {
                "albumKey": "years",
                "key": category["key"],
                "name": category["name"],
                "subtitle": category.get("subtitle", ""),
                "kind": "collection",
                "folder": "",
                "count": len(items),
                "countLabel": f"{len(items)} 张",
                "cover": cover_of(items),
                "dateRange": date_range(items),
            }
        )
    sections.extend(years_sections)

    def album_cover(key: str) -> str:
        candidates = [s for s in sections if s["albumKey"] == key and s["count"] > 0]
        return candidates[0]["cover"] if candidates else "/lg/photos/photo-1.jpg"

    all_cover = public_thumb(visible[-1]) if visible else "/lg/photos/photo-1.jpg"
    today_sections = primary_sections.get("today", [])
    travel_sections = primary_sections.get("travel", [])
    daily_sections = primary_sections.get("daily", [])
    years_count = len(years_photo_ids)
    about_cover = public_thumb(story_photos[0]) if story_photos else "/lg/photos/photo-1.jpg"

    albums = [
        {
            "key": "all",
            "name": "拾光而行",
            "subtitle": "所有照片，按年月收好",
            "kind": "library",
            "count": len(site_photos),
            "countLabel": f"{len(site_photos)} 张",
            "cover": all_cover,
        },
        {
            "key": "today",
            "name": "今日礼成",
            "subtitle": "那些重要的日子",
            "kind": "shelf",
            "count": len(today_sections),
            "countLabel": f"{len(today_sections)} 个场景",
            "cover": album_cover("today"),
        },
        {
            "key": "travel",
            "name": "走走停停",
            "subtitle": "去过的城市，慢慢收好",
            "kind": "shelf",
            "count": len(travel_sections),
            "countLabel": f"{len(travel_sections)} 座城市",
            "cover": album_cover("travel"),
        },
        {
            "key": "daily",
            "name": "柴米油盐",
            "subtitle": "平常日子，也值得记住",
            "kind": "shelf",
            "count": len(daily_sections),
            "countLabel": f"{len(daily_sections)} 组日常",
            "cover": album_cover("daily"),
        },
        {
            "key": "years",
            "name": "岁岁年年",
            "subtitle": "和家里人、老朋友坐在一起",
            "kind": "collection",
            "count": years_count,
            "countLabel": f"{years_count} 张合照",
            "cover": album_cover("years"),
        },
        {
            "key": "about",
            "name": "此心安处",
            "subtitle": "关于我们，慢慢写",
            "kind": "story",
            "count": len(story_photos),
            "countLabel": "关于我们",
            "cover": about_cover,
        },
    ]

    story = {
        "title": about.get("title", "此心安处"),
        "subtitle": about.get("subtitle", "关于我们，慢慢写。"),
        "photos": [site_by_id[photo_id] for photo_id in story_photo_ids[:2] if photo_id in site_by_id],
        "chapters": [
            chapter for chapter in about.get("chapters", [])
            if isinstance(chapter, dict) and chapter.get("title")
        ],
    }

    site_data = {
        "generatedAt": datetime.now().isoformat(timespec="seconds"),
        "albums": albums,
        "sections": sections,
        "photos": site_photos,
        "story": story,
    }
    save_json(SITE_DATA_PATH, site_data)

    print(
        f"完成：新增 {added}，重复 {duplicates}，跳过 {skipped}，"
        f"不支持 {unsupported}，损坏 {corrupt}，恢复/移动 {restored}；"
        f"照片总数 {len(site_photos)}，二级页 {len(sections)}。"
    )
    print(f"网站数据：{SITE_DATA_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
