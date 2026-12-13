#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一次投放多张照片，跑完整照片站工作流。

覆盖：
- 一批 9 张照片，同时进入已有场景、已有城市、已有日常主题；
- 新城市、新主题、主相册根目录“未分组”；
- 编号、分类、网页派生图；
- 批量待写清单，写回 3 条说明；
- 岁岁年年合集、此心安处故事页；
- Next 静态构建、本地 HTTP 预览；
- 最后恢复 13 张真实台账和原来的 content/review。

用法：
    py -3 tools\\batch_test.py
    py -3 tools\\batch_test.py --keep   # 保留测试照片，方便手工看页面
    py -3 tools\\batch_test.py --cleanup-only
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
INBOX = ROOT / "00_Inbox"
LIBRARY = ROOT / "01_照片库"
PUBLIC = ROOT / "public" / "photos"
THUMBS = PUBLIC / "thumbs"
CATALOG = ROOT / "catalog.json"
GENERATED = ROOT / "content" / "photos.generated.json"
COLLECTIONS = ROOT / "content" / "collections.json"
ABOUT = ROOT / "content" / "about.json"
REVIEW = ROOT / "review"
LOGS = ROOT / "logs"
PY = sys.executable
NPM = shutil.which("npm") or shutil.which("npm.cmd") or "npm.cmd"
TAG = "batch"
NEW_CITY = "99_批量测试城"
NEW_THEME = "99_批量测试主题"

PLAN = [
    ("P000001", "00_Inbox/02_今日礼成/02_婚礼/batch_wedding_1.jpg", "2026-12-06"),
    ("P000003", "00_Inbox/02_今日礼成/02_婚礼/batch_wedding_2.jpg", "2026-12-07"),
    ("P000012", "00_Inbox/02_今日礼成/04_孩子周岁/batch_baby.jpg", "2026-12-08"),
    ("P000005", "00_Inbox/03_走走停停/青岛/batch_qingdao.jpg", "2026-10-02"),
    ("P000006", f"00_Inbox/03_走走停停/{NEW_CITY}/batch_city_1.jpg", "2026-10-03"),
    ("P000007", f"00_Inbox/03_走走停停/{NEW_CITY}/batch_city_2.jpg", "2026-10-04"),
    ("P000008", "00_Inbox/04_柴米油盐/02_好好吃饭/batch_food.jpg", "2026-12-09"),
    ("P000009", f"00_Inbox/04_柴米油盐/{NEW_THEME}/batch_theme.jpg", "2026-12-10"),
    ("P000010", "01_照片库/04_柴米油盐/batch_direct_root.jpg", "2026-12-11"),
]

EXPECTED = {
    "batch_wedding_1.jpg": ("今日礼成", "婚礼"),
    "batch_wedding_2.jpg": ("今日礼成", "婚礼"),
    "batch_baby.jpg": ("今日礼成", "孩子周岁"),
    "batch_qingdao.jpg": ("走走停停", "青岛"),
    "batch_city_1.jpg": ("走走停停", "批量测试城"),
    "batch_city_2.jpg": ("走走停停", "批量测试城"),
    "batch_food.jpg": ("柴米油盐", "好好吃饭"),
    "batch_theme.jpg": ("柴米油盐", "批量测试主题"),
    "batch_direct_root.jpg": ("柴米油盐", "未分组"),
}


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def run(cmd: list[str], *, env: dict | None = None, quiet: bool = False) -> str:
    if not quiet:
        print("$", " ".join(str(part) for part in cmd))
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if proc.stdout and not quiet:
        print(proc.stdout.rstrip())
    if proc.returncode != 0:
        raise RuntimeError(f"命令失败（{proc.returncode}）：{' '.join(str(p) for p in cmd)}")
    return proc.stdout


def npm_run() -> None:
    command = f'"{NPM}" run build'
    print("$", command)
    proc = subprocess.run(
        command,
        cwd=str(ROOT),
        shell=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    print(proc.stdout[-1200:])
    if proc.returncode != 0:
        raise RuntimeError(f"npm run build 失败：{proc.returncode}")


def make_variant(source_id: str, target: Path, index: int, date: str) -> Path:
    catalog = read_json(CATALOG)
    entry = next(item for item in catalog["photos"] if item["id"] == source_id)
    source = ROOT / entry["path"]
    if not source.exists():
        raise RuntimeError(f"源照片不存在：{source}")

    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image = image.convert("RGB")
        width, height = image.size
        # 每张裁掉不同边角，保证哈希不同。
        left = index % 2
        top = (index // 2) % 2
        right = width - (1 + (index // 4) % 2)
        bottom = height - (1 + (index // 8) % 2)
        image = image.crop((left, top, max(left + 1, right), max(top + 1, bottom)))
        image.save(target, "JPEG", quality=91, optimize=True)

    stamp = datetime.strptime(date, "%Y-%m-%d").timestamp()
    os.utime(target, (stamp, stamp))
    return target


def section_by_name(data: dict, album_key: str, name: str) -> dict | None:
    return next(
        (
            section
            for section in data.get("sections", [])
            if section.get("albumKey") == album_key and section.get("name") == name
        ),
        None,
    )


def catalog_map() -> dict[str, dict]:
    return {item["id"]: item for item in read_json(CATALOG).get("photos", [])}


def set_caption_in_review(photo_id: str, caption: str) -> None:
    path = REVIEW / "待写.md"
    text = path.read_text(encoding="utf-8")
    marker = f"## {photo_id}"
    start = text.index(marker)
    next_start = text.find("\n## ", start + len(marker))
    end = next_start if next_start != -1 else len(text)
    block = text[start:end]
    if "说明：" not in block:
        raise RuntimeError(f"{photo_id} 的待写块没有“说明：”")
    block = re.sub(
        r"(说明：)[\s\S]*?(?=\n## |\Z)",
        r"\1\n" + caption + "\n\n",
        block,
        count=1,
    )
    path.write_text(text[:start] + block + text[end:], encoding="utf-8")


def wait_http(url: str, timeout: float = 10.0) -> int:
    deadline = time.time() + timeout
    last: Exception | None = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as response:
                return response.status
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(0.3)
    raise RuntimeError(f"HTTP 未就绪：{url} ({last})")


def remove_tree(path: Path) -> None:
    """只清理测试留下的空目录；目录里有用户文件就保留。"""
    if not path.exists():
        return
    if any(child.is_file() for child in path.rglob("*")):
        print(f"[keep] 目录里还有文件，保留：{path}")
        return
    for child in sorted(path.rglob("*"), reverse=True):
        if child.is_dir():
            child.rmdir()
    if path.exists():
        path.rmdir()


def backup(backup_dir: Path) -> None:
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CATALOG, backup_dir / "catalog.json")
    shutil.copy2(GENERATED, backup_dir / "photos.generated.json")
    shutil.copy2(COLLECTIONS, backup_dir / "collections.json")
    shutil.copy2(ABOUT, backup_dir / "about.json")
    if REVIEW.exists():
        shutil.copytree(REVIEW, backup_dir / "review")


def restore(backup_dir: Path, test_ids: set[str], test_dirs: list[Path]) -> None:
    print("\n=== 清理并恢复 ===")
    for path in list(LIBRARY.rglob("*")):
        if not path.is_file():
            continue
        if path.stem in test_ids or path.name.startswith("batch_"):
            path.unlink(missing_ok=True)

    for path in list(INBOX.rglob("*")):
        if path.is_file() and path.name.startswith("batch_"):
            path.unlink(missing_ok=True)

    for photo_id in test_ids:
        (PUBLIC / f"{photo_id}.jpg").unlink(missing_ok=True)
        (THUMBS / f"{photo_id}.jpg").unlink(missing_ok=True)

    for folder in test_dirs:
        remove_tree(folder)

    if REVIEW.exists():
        shutil.rmtree(REVIEW)
    if (backup_dir / "review").exists():
        shutil.copytree(backup_dir / "review", REVIEW)

    for name, target in (
        ("catalog.json", CATALOG),
        ("photos.generated.json", GENERATED),
        ("collections.json", COLLECTIONS),
        ("about.json", ABOUT),
    ):
        source = backup_dir / name
        if source.exists():
            shutil.copy2(source, target)

    run([PY, str(ROOT / "tools" / "build_site.py")])
    npm_run()
    final = read_json(CATALOG)
    generated = read_json(GENERATED)
    print(
        f"恢复后：照片 {len(final.get('photos', []))} 张，"
        f"相册 {len(generated.get('albums', []))} 个，"
        f"二级页 {len(generated.get('sections', []))} 个"
    )
    if len(final.get("photos", [])) != 13:
        raise RuntimeError("恢复后照片不是 13 张")
    if len(generated.get("albums", [])) != 6:
        raise RuntimeError("恢复后相册不是 6 个")


def cleanup_only() -> int:
    # 找最近一次 batch backup，按其中 catalog 基线清理所有 batch 文件。
    backups = sorted(LOGS.glob("batch-test-backup-*"), reverse=True)
    if not backups:
        print("没有找到 batch-test-backup-*，无需清理。")
        return 0
    backup_dir = backups[0]
    baseline = read_json(backup_dir / "catalog.json")
    baseline_ids = {item["id"] for item in baseline.get("photos", [])}
    current = read_json(CATALOG)
    test_ids = {item["id"] for item in current.get("photos", [])} - baseline_ids
    test_dirs = [
        LIBRARY / "03_走走停停" / NEW_CITY,
        LIBRARY / "04_柴米油盐" / NEW_THEME,
        INBOX / "02_今日礼成" / "02_婚礼",
        INBOX / "02_今日礼成" / "04_孩子周岁",
        INBOX / "03_走走停停" / "青岛",
        INBOX / "03_走走停停" / NEW_CITY,
        INBOX / "04_柴米油盐" / "02_好好吃饭",
        INBOX / "04_柴米油盐" / NEW_THEME,
    ]
    restore(backup_dir, test_ids, test_dirs)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keep", action="store_true", help="保留测试照片，方便手工看页面")
    parser.add_argument("--cleanup-only", action="store_true", help="只清理上一次测试")
    args = parser.parse_args()

    if args.cleanup_only:
        return cleanup_only()

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = LOGS / f"batch-test-backup-{stamp}"
    backup(backup_dir)
    baseline = read_json(CATALOG)
    baseline_ids = {item["id"] for item in baseline.get("photos", [])}
    test_ids: set[str] = set()
    test_dirs = [
        LIBRARY / "03_走走停停" / NEW_CITY,
        LIBRARY / "04_柴米油盐" / NEW_THEME,
        INBOX / "02_今日礼成" / "02_婚礼",
        INBOX / "02_今日礼成" / "04_孩子周岁",
        INBOX / "03_走走停停" / "青岛",
        INBOX / "03_走走停停" / NEW_CITY,
        INBOX / "04_柴米油盐" / "02_好好吃饭",
        INBOX / "04_柴米油盐" / NEW_THEME,
    ]
    started = time.time()
    report = {"ok": False, "backup": str(backup_dir), "checks": []}

    try:
        print("=== 1. 一次投放 9 张 ===")
        for index, (source_id, rel, date) in enumerate(PLAN):
            make_variant(source_id, ROOT / rel, index, date)
        print(f"已投放 {len(PLAN)} 张，分布在 6 个目标位置")

        run([PY, str(ROOT / "tools" / "build_site.py")])
        catalog = read_json(CATALOG)
        after = {item["id"]: item for item in catalog.get("photos", [])}
        new_ids = set(after) - baseline_ids
        test_ids |= new_ids
        if len(new_ids) != len(PLAN):
            raise RuntimeError(f"应新增 {len(PLAN)} 个编号，实际 {len(new_ids)}")

        for photo_id in sorted(new_ids):
            entry = after[photo_id]
            expected = EXPECTED.get(entry.get("originalName", ""))
            if expected is None:
                raise RuntimeError(f"未知测试照片：{entry.get('originalName')}")
            actual = (entry.get("album", ""), entry.get("section", ""))
            if actual != expected:
                raise RuntimeError(f"{photo_id} 分类错误：{actual}，应为 {expected}")
            if not (ROOT / entry["path"]).exists():
                raise RuntimeError(f"{photo_id} 原图不存在")
            if not (PUBLIC / f"{photo_id}.jpg").exists():
                raise RuntimeError(f"{photo_id} 网页图不存在")
            if not (THUMBS / f"{photo_id}.jpg").exists():
                raise RuntimeError(f"{photo_id} 缩略图不存在")
        report["newIds"] = sorted(new_ids)
        report["checks"].append("9 张同时入库、编号、分类、派生图：通过")

        generated = read_json(GENERATED)
        if generated["photos"].__len__() != 13 + len(PLAN):
            raise RuntimeError("全量照片数不对")
        if not section_by_name(generated, "travel", "批量测试城"):
            raise RuntimeError("新城市没有生成卡片")
        if section_by_name(generated, "travel", "批量测试城")["count"] != 2:
            raise RuntimeError("新城市计数不对")
        if not section_by_name(generated, "daily", "批量测试主题"):
            raise RuntimeError("新主题没有生成卡片")
        if not section_by_name(generated, "daily", "未分组"):
            raise RuntimeError("主相册根目录照片没有进入未分组卡")
        if section_by_name(generated, "today", "孩子周岁")["count"] != 1:
            raise RuntimeError("孩子周岁没有填上")
        report["checks"].append("新城市 / 新主题 / 未分组 / 孩子周岁：通过")

        print("\n=== 2. 生成待写清单，批量写回 3 条说明 ===")
        run([PY, str(ROOT / "tools" / "make_review.py")])
        ordered_ids = sorted(new_ids)
        captions = {
            ordered_ids[0]: "批量测试：这张写给婚礼。",
            ordered_ids[1]: "批量测试：这张写给旅行。",
            ordered_ids[2]: "批量测试：这张写给日常。",
        }
        for photo_id, caption in captions.items():
            set_caption_in_review(photo_id, caption)
        run([PY, str(ROOT / "tools" / "read_review.py")])
        catalog = read_json(CATALOG)
        after = {item["id"]: item for item in catalog.get("photos", [])}
        for photo_id, caption in captions.items():
            if after[photo_id].get("caption") != caption:
                raise RuntimeError(f"{photo_id} 说明没有写回")
        generated = read_json(GENERATED)
        by_id = {item["id"]: item for item in generated["photos"]}
        for photo_id, caption in captions.items():
            if by_id[photo_id].get("caption") != caption:
                raise RuntimeError(f"{photo_id} 网站说明没有更新")
        report["captions"] = captions
        report["checks"].append("批量待写清单与 3 条说明写回：通过")

        print("\n=== 3. 写入合集和故事页 ===")
        collections = read_json(COLLECTIONS)
        family_id, friends_id_1, friends_id_2 = ordered_ids[0], ordered_ids[1], ordered_ids[2]
        collections["photos"].setdefault("family", [])
        collections["photos"].setdefault("friends", [])
        if family_id not in collections["photos"]["family"]:
            collections["photos"]["family"].append(family_id)
        for photo_id in (friends_id_1, friends_id_2):
            if photo_id not in collections["photos"]["friends"]:
                collections["photos"]["friends"].append(photo_id)
        write_json(COLLECTIONS, collections)

        about = read_json(ABOUT)
        about["photos"] = [family_id, "P000012"]
        about["chapters"] = list(about.get("chapters", [])) + [
            {"title": "批量测试章节", "text": "这一段只在批量测试时出现。"}
        ]
        write_json(ABOUT, about)
        run([PY, str(ROOT / "tools" / "build_site.py")])

        generated = read_json(GENERATED)
        years_friends = section_by_name(generated, "years", "老友记")
        if years_friends is None or years_friends["count"] < 2:
            raise RuntimeError("合集没有接收新照片")
        if generated["story"]["photos"][0]["id"] != family_id:
            raise RuntimeError("故事页没有接收新照片")
        if not any(chapter.get("title") == "批量测试章节" for chapter in generated["story"]["chapters"]):
            raise RuntimeError("故事页章节没有写入")
        report["checks"].append("岁岁年年合集 / 此心安处故事：通过")

        print("\n=== 4. 静态构建 ===")
        npm_run()
        city = section_by_name(generated, "travel", "批量测试城")
        theme = section_by_name(generated, "daily", "批量测试主题")
        if city is None or theme is None:
            raise RuntimeError("构建数据里找不到新分类")
        for rel in (
            "out/index.html",
            f"out/album/travel/{city['key']}/index.html",
            "out/album/today/zhousui/index.html",
            f"out/album/daily/{theme['key']}/index.html",
            "out/album/daily/unsorted/index.html",
            "out/album/about/index.html",
        ):
            if not (ROOT / rel).exists():
                raise RuntimeError(f"静态页缺失：{rel}")
        report["checks"].append("Next 静态构建与所有新页面：通过")

        print("\n=== 5. 本地 HTTP 预览 ===")
        server = subprocess.Popen(
            [PY, "-m", "http.server", "8101", "--directory", str(ROOT / "out")],
            cwd=str(ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            urls = [
                "http://127.0.0.1:8101/",
                f"http://127.0.0.1:8101/album/travel/{city['key']}/",
                "http://127.0.0.1:8101/album/today/zhousui/",
                f"http://127.0.0.1:8101/album/daily/{theme['key']}/",
                "http://127.0.0.1:8101/album/daily/unsorted/",
                "http://127.0.0.1:8101/album/about/",
                f"http://127.0.0.1:8101/photos/{family_id}.jpg",
            ]
            for url in urls:
                if wait_http(url) != 200:
                    raise RuntimeError(f"HTTP 不是 200：{url}")
        finally:
            server.terminate()
            server.wait(timeout=10)
        report["checks"].append("本地 HTTP：首页、新城市、孩子周岁、新主题、未分组、故事页、照片：通过")

        report["ok"] = True
        report["finishedAt"] = datetime.now().isoformat(timespec="seconds")
        (LOGS / "batch-test-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print("\n批量流程全部通过：")
        for check in report["checks"]:
            print("  ✓", check)

        if args.keep:
            print("\n已保留测试数据。看完后运行：")
            print("  py -3 tools\\batch_test.py --cleanup-only")
            return 0

    finally:
        if report.get("ok") and not args.keep:
            restore(backup_dir, test_ids, test_dirs)
        elif not report.get("ok"):
            # 失败时也尽量恢复，避免污染真实台账。
            try:
                restore(backup_dir, test_ids, test_dirs)
            except Exception as exc:  # noqa: BLE001
                print(f"[cleanup-error] {exc}")

    if not report.get("ok"):
        print("\n批量测试失败，已尝试清理。")
        return 1
    print("\n批量测试通过，已恢复 13 张真实台账。")
    print("报告：logs\\batch-test-report.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
