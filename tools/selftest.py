#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在本地把照片墙的完整链路跑一遍，结束后恢复真实台账。

覆盖：
- Inbox 新照片、直接放进相册文件夹、新文件夹空相册；
- 重复件、HEIC、损坏图片；
- 改名、换相册、删除后恢复、同路径换图；
- 生成待写清单、写回说明；
- Next 静态构建、GitHub Pages 子路径构建；
- 本地 HTTP 预览；
- 推到本地 bare 仓库（只验证 Git 链路，不联网）。

真实照片只读复制；所有测试文件用 selftest / 99_自测 前缀，结束后清掉。
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
INBOX = ROOT / "00_Inbox"
LIBRARY = ROOT / "01_照片库"
DUP = ROOT / "_Duplicates"
UNSUPPORTED = ROOT / "_Unsupported"
CORRUPT = ROOT / "_Corrupt"
CATALOG = ROOT / "catalog.json"
GENERATED = ROOT / "content" / "photos.generated.json"
REVIEW = ROOT / "review"
PUBLIC = ROOT / "public" / "photos"
THUMBS = PUBLIC / "thumbs"
LOGS = ROOT / "logs"
GIT = ROOT / "bin" / "git" / "cmd" / "git.exe"
PY = sys.executable
NPM = shutil.which("npm") or shutil.which("npm.cmd") or "npm.cmd"

TEST_SCENE = "99_自测场景"
EMPTY_SCENE = "98_空场景"
TEST_CITY = "99_自测城"
TEST_DAILY = "99_自测主题"
TEST_INBOX_PHOTO = "selftest_inbox.jpg"
TEST_DIRECT_PHOTO = "selftest_direct.jpg"
TEST_DUP_PHOTO = "selftest_duplicate.jpg"
TEST_HEIC = "selftest_photo.heic"
TEST_BAD = "selftest_corrupt.jpg"
TEST_CAPTION = "自测时写下的一句话。"

TEST_DIRS = [
    LIBRARY / "02_今日礼成" / TEST_SCENE,
    LIBRARY / "02_今日礼成" / EMPTY_SCENE,
    LIBRARY / "03_走走停停" / TEST_CITY,
    LIBRARY / "04_柴米油盐" / TEST_DAILY,
    INBOX / "02_今日礼成" / TEST_SCENE,
    INBOX / "03_走走停停" / TEST_CITY,
]


def run(cmd: list[str], *, cwd: Path = ROOT, env: dict | None = None, quiet: bool = False) -> str:
    if not quiet:
        print("$", " ".join(str(part) for part in cmd))
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if proc.stdout:
        print(proc.stdout.rstrip())
    if proc.returncode != 0:
        raise RuntimeError(f"命令失败（{proc.returncode}）：{' '.join(str(p) for p in cmd)}")
    return proc.stdout


def npm_run(env: dict | None = None, quiet: bool = False) -> str:
    command = f'"{NPM}" run build'
    if not quiet:
        print("$", command)
    proc = subprocess.run(
        command,
        cwd=str(ROOT),
        env=env,
        shell=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if not quiet:
        print(proc.stdout[-2000:])
    if proc.returncode != 0:
        raise RuntimeError(f"npm run build 失败：{proc.returncode}")
    return proc.stdout


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build() -> dict:
    run([PY, str(ROOT / "tools" / "build_site.py")])
    return read_json(CATALOG)


def catalog_map(catalog: dict) -> dict[str, dict]:
    return {item["id"]: item for item in catalog.get("photos", [])}


def generated_map(data: dict) -> dict[str, dict]:
    return {item["id"]: item for item in data.get("photos", [])}


def album_by_name(data: dict, name: str) -> dict | None:
    return next((album for album in data.get("albums", []) if album.get("name") == name), None)


def section_by_name(data: dict, album_key: str, name: str) -> dict | None:
    return next(
        (
            section
            for section in data.get("sections", [])
            if section.get("albumKey") == album_key and section.get("name") == name
        ),
        None,
    )


def copy_from_library(photo_id: str, target: Path) -> Path:
    catalog = read_json(CATALOG)
    entry = catalog_map(catalog)[photo_id]
    source = ROOT / entry["path"]
    assert source.exists(), f"源照片不存在：{source}"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    return target


def make_variant(photo_id: str, target: Path) -> Path:
    """复制一张真实照片，但裁掉 1 像素，保证哈希不同。"""
    catalog = read_json(CATALOG)
    entry = catalog_map(catalog)[photo_id]
    source = ROOT / entry["path"]
    assert source.exists(), f"源照片不存在：{source}"
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image = image.convert("RGB")
        width, height = image.size
        image = image.crop((0, 0, max(1, width - 1), max(1, height - 1)))
        image.save(target, "JPEG", quality=90, optimize=True)
    return target


def record_new_ids(before: set[str], after: dict) -> set[str]:
    return set(after) - before


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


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


def set_caption_in_review(photo_id: str, caption: str) -> None:
    path = REVIEW / "待写.md"
    text = path.read_text(encoding="utf-8")
    marker = f"## {photo_id}"
    start = text.index(marker)
    next_start = text.find("\n## ", start + len(marker))
    end = next_start if next_start != -1 else len(text)
    block = text[start:end]
    if "说明：" not in block:
        raise AssertionError(f"{photo_id} 的待写块没有“说明：”")
    block = re.sub(
        r"(说明：)[\s\S]*?(?=\n## |\Z)",
        r"\1\n" + caption + "\n\n",
        block,
        count=1,
    )
    path.write_text(text[:start] + block + text[end:], encoding="utf-8")


def cleanup(
    backup_dir: Path,
    baseline_ids: set[str],
    test_ids: set[str],
    review_backup: Path,
    remote_added: bool,
    bare_repo: Path,
) -> None:
    print("\n=== 清理测试痕迹 ===")

    if remote_added:
        subprocess.run(
            [str(GIT), "remote", "remove", "selftest"],
            cwd=str(ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    if bare_repo.exists():
        shutil.rmtree(bare_repo, ignore_errors=True)

    current: set[str] = set()
    if CATALOG.exists():
        try:
            current = set(catalog_map(read_json(CATALOG)))
        except Exception:
            current = set()
    remove_ids = (current - baseline_ids) | test_ids

    for path in list(LIBRARY.rglob("*")):
        if not path.is_file():
            continue
        if path.stem in remove_ids or "selftest" in path.name.lower():
            path.unlink(missing_ok=True)

    for path in list(INBOX.rglob("*")):
        if path.is_file() and "selftest" in path.name.lower():
            path.unlink(missing_ok=True)

    for bucket in (DUP, UNSUPPORTED, CORRUPT):
        if not bucket.exists():
            continue
        for path in list(bucket.iterdir()):
            if not path.is_file():
                continue
            if "selftest" in path.name.lower() or any(
                path.name.startswith(f"{photo_id}__") for photo_id in remove_ids
            ):
                path.unlink(missing_ok=True)

    for photo_id in remove_ids:
        (PUBLIC / f"{photo_id}.jpg").unlink(missing_ok=True)
        (THUMBS / f"{photo_id}.jpg").unlink(missing_ok=True)

    for folder in TEST_DIRS:
        if folder.exists():
            for child in sorted(folder.rglob("*"), reverse=True):
                if child.is_file():
                    child.unlink(missing_ok=True)
                elif child.is_dir():
                    child.rmdir()
            folder.rmdir()

    hold = LOGS / "selftest-hold.jpg"
    hold.unlink(missing_ok=True)

    if review_backup.exists():
        if REVIEW.exists():
            shutil.rmtree(REVIEW)
        shutil.copytree(review_backup, REVIEW)

    for name in ("catalog.json", "photos.generated.json"):
        source = backup_dir / name
        target = CATALOG if name == "catalog.json" else GENERATED
        if source.exists():
            shutil.copy2(source, target)

    # 清理后重建一次，确认真实台账回到基线。
    run([PY, str(ROOT / "tools" / "build_site.py")])
    final = read_json(CATALOG)
    assert_true(set(catalog_map(final)) == baseline_ids, "清理后照片台账没有回到基线")


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = LOGS / f"selftest-backup-{stamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CATALOG, backup_dir / "catalog.json")
    shutil.copy2(GENERATED, backup_dir / "photos.generated.json")
    review_backup = backup_dir / "review"
    shutil.copytree(REVIEW, review_backup)

    baseline_catalog = read_json(CATALOG)
    baseline_ids = set(catalog_map(baseline_catalog))
    baseline_generated = read_json(GENERATED)
    test_ids: set[str] = set()
    bare_repo = LOGS / "selftest-remote.git"
    remote_added = False
    cleanup_done = False
    steps: list[str] = []
    started = time.time()

    try:
        print("=== 0. 基线 ===")
        print(f"照片 {len(baseline_ids)} 张；备份在 {backup_dir}")
        assert_true(len(baseline_ids) == 13, f"基线应为 13 张，实际 {len(baseline_ids)}")

        print("\n=== 1. Inbox 新照片进入场景 ===")
        source = make_variant(
            "P000002",
            INBOX / "02_今日礼成" / TEST_SCENE / TEST_INBOX_PHOTO,
        )
        assert_true(source.exists(), "Inbox 测试照片没生成成功")
        catalog = build()
        new_ids = record_new_ids(baseline_ids, catalog_map(catalog))
        test_ids |= new_ids
        assert_true(len(new_ids) == 1, f"Inbox 新照片应新增 1 条，实际 {len(new_ids)}")
        inbox_id = next(iter(new_ids))
        entry = catalog_map(catalog)[inbox_id]
        assert_true(entry["album"] == "今日礼成", f"主相册名不对：{entry['album']}")
        assert_true(entry["section"] == "自测场景", f"二级分类不对：{entry['section']}")
        assert_true(
            entry["folder"] == f"02_今日礼成/{TEST_SCENE}",
            f"入库路径不对：{entry['folder']}",
        )
        assert_true((ROOT / entry["path"]).exists(), "入库后的照片文件不存在")
        generated = read_json(GENERATED)
        test_section = section_by_name(generated, "today", "自测场景")
        assert_true(test_section is not None, "网站数据没有新场景")
        assert_true(test_section["count"] == 1, "新场景计数不对")
        steps.append("Inbox 新照片进入场景：通过")

        print("\n=== 2. 直接放进已有二级分类 ===")
        direct_source = make_variant(
            "P000005",
            LIBRARY / "04_柴米油盐" / TEST_DAILY / TEST_DIRECT_PHOTO,
        )
        assert_true(direct_source.exists(), "直接投放测试照片没生成成功")
        before_direct = set(catalog_map(read_json(CATALOG)))
        catalog = build()
        new_direct_ids = set(catalog_map(catalog)) - before_direct
        assert_true(len(new_direct_ids) == 1, f"直接投放应新增 1 条，实际 {len(new_direct_ids)}")
        direct_id = next(iter(new_direct_ids))
        test_ids |= new_direct_ids
        entry = catalog_map(catalog)[direct_id]
        assert_true(
            entry["folder"] == f"04_柴米油盐/{TEST_DAILY}",
            f"直接投放归错分类：{entry['folder']}",
        )
        assert_true(entry["section"] == "自测主题", f"直接投放二级分类不对：{entry['section']}")
        assert_true((ROOT / entry["path"]).exists(), "直接投放后的文件不存在")
        assert_true(not direct_source.exists(), "直接投放后旧文件名还在，应该已重命名")
        steps.append("直接放进二级分类：通过")

        print("\n=== 3. 新空二级文件夹自动成为空场景 ===")
        (LIBRARY / "02_今日礼成" / EMPTY_SCENE).mkdir(parents=True, exist_ok=True)
        build()
        generated = read_json(GENERATED)
        empty_section = section_by_name(generated, "today", "空场景")
        assert_true(empty_section is not None, "空文件夹没有成为空场景")
        assert_true(empty_section["count"] == 0, "空场景计数不是 0")
        steps.append("新空二级文件夹：通过")

        print("\n=== 4. 重复件 ===")
        inbox_path = ROOT / catalog_map(read_json(CATALOG))[inbox_id]["path"]
        duplicate_source = INBOX / TEST_DUP_PHOTO
        shutil.copy2(inbox_path, duplicate_source)
        assert_true(duplicate_source.exists(), "重复件没生成成功")
        before_ids = set(catalog_map(read_json(CATALOG)))
        build()
        after_ids = set(catalog_map(read_json(CATALOG)))
        assert_true(before_ids == after_ids, "重复件不应该新增编号")
        duplicate_target = DUP / f"{inbox_id}__{TEST_DUP_PHOTO}"
        assert_true(duplicate_target.exists(), f"重复件没有进 _Duplicates：{duplicate_target}")
        steps.append("重复件：通过")

        print("\n=== 5. HEIC 与损坏图片 ===")
        (INBOX / TEST_HEIC).write_bytes(b"not a real heic")
        (INBOX / TEST_BAD).write_bytes(b"not a real jpg")
        before_next = int(read_json(CATALOG).get("nextId", 1))
        build()
        assert_true((UNSUPPORTED / TEST_HEIC).exists(), "HEIC 没有进 _Unsupported")
        corrupt_files = list(CORRUPT.glob("*selftest_corrupt*"))
        assert_true(len(corrupt_files) == 1, "损坏图片没有进 _Corrupt")
        test_ids.add(f"P{before_next:06d}")
        after_next = int(read_json(CATALOG).get("nextId", 1))
        assert_true(after_next > before_next, "损坏图片也应消耗编号，编号不能回退")
        steps.append("HEIC / 损坏图片：通过")

        print("\n=== 6. 改名后恢复规范编号 ===")
        direct_entry = catalog_map(read_json(CATALOG))[direct_id]
        direct_path = ROOT / direct_entry["path"]
        renamed = direct_path.parent / "selftest_renamed.jpg"
        direct_path.rename(renamed)
        build()
        after_entry = catalog_map(read_json(CATALOG))[direct_id]
        assert_true(after_entry["path"].endswith(f"{direct_id}.jpg"), "改名后没有恢复规范文件名")
        assert_true((ROOT / after_entry["path"]).exists(), "改名恢复后的文件不存在")
        steps.append("改名恢复：通过")

        print("\n=== 7. 换主相册/二级分类不换编号 ===")
        before_move = catalog_map(read_json(CATALOG))[direct_id]
        old_path = ROOT / before_move["path"]
        new_dir = LIBRARY / "03_走走停停" / TEST_CITY
        new_dir.mkdir(parents=True, exist_ok=True)
        new_path = new_dir / old_path.name
        shutil.move(str(old_path), str(new_path))
        build()
        moved_entry = catalog_map(read_json(CATALOG))[direct_id]
        assert_true(
            moved_entry["folder"] == f"03_走走停停/{TEST_CITY}",
            "换分类后 folder 没更新",
        )
        assert_true(moved_entry["album"] == "走走停停", "换分类后 album 没更新")
        assert_true(moved_entry["section"] == "自测城", "换分类后 section 没更新")
        assert_true((ROOT / moved_entry["path"]).exists(), "换分类后文件不存在")
        assert_true(not list(DUP.glob(f"{direct_id}__*")), "换分类被误判成了重复件")
        steps.append("换主相册/二级分类不换编号：通过")

        print("\n=== 8. 删除后恢复 ===")
        moved_path = ROOT / moved_entry["path"]
        hold = LOGS / "selftest-hold.jpg"
        shutil.move(str(moved_path), str(hold))
        build()
        missing_entry = catalog_map(read_json(CATALOG))[direct_id]
        assert_true(missing_entry["status"] == "missing", "删除后状态不是 missing")
        assert_true(direct_id not in generated_map(read_json(GENERATED)), "删除后仍出现在网站数据里")
        shutil.move(str(hold), str(moved_path))
        build()
        restored_entry = catalog_map(read_json(CATALOG))[direct_id]
        assert_true(restored_entry["status"] != "missing", "放回后状态没有恢复")
        assert_true(direct_id in generated_map(read_json(GENERATED)), "放回后没有回到网站数据")
        steps.append("删除后恢复：通过")

        print("\n=== 8b. 删除后从 Inbox 重新放回 ===")
        shutil.move(str(ROOT / restored_entry["path"]), str(hold))
        build()
        assert_true(
            catalog_map(read_json(CATALOG))[direct_id]["status"] == "missing",
            "删除后没有标 missing",
        )
        readd = INBOX / "03_走走停停" / TEST_CITY / "selftest_readd.jpg"
        readd.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(hold), str(readd))
        before_readd_ids = set(catalog_map(read_json(CATALOG)))
        build()
        readd_entry = catalog_map(read_json(CATALOG))[direct_id]
        assert_true(set(catalog_map(read_json(CATALOG))) == before_readd_ids, "重新放回不应新增编号")
        assert_true(
            readd_entry["folder"] == f"03_走走停停/{TEST_CITY}",
            "重新放回后分类没有按 Inbox 文件夹更新",
        )
        assert_true(readd_entry["section"] == "自测城", "重新放回后二级分类没有更新")
        assert_true(readd_entry["status"] != "missing", "重新放回后状态没有恢复")
        assert_true((ROOT / readd_entry["path"]).exists(), "重新放回后的文件不存在")
        steps.append("删除后从 Inbox 重新放回：通过")

        print("\n=== 9. 同路径换图 ===")
        old_entry = catalog_map(read_json(CATALOG))[inbox_id]
        old_path = ROOT / old_entry["path"]
        make_variant("P000003", old_path)
        build()
        after = catalog_map(read_json(CATALOG))
        assert_true(after[inbox_id]["status"] == "missing", "同路径换图后旧编号没有标 missing")
        replacement_ids = set(after) - set(catalog_map(baseline_catalog)) - {direct_id}
        replacement_ids.discard(inbox_id)
        assert_true(len(replacement_ids) >= 1, "同路径换图没有生成新编号")
        test_ids |= replacement_ids
        steps.append("同路径换图：通过")

        print("\n=== 10. 待写清单与写回 ===")
        run([PY, str(ROOT / "tools" / "make_review.py")])
        review_text = (REVIEW / "待写.md").read_text(encoding="utf-8")
        target_id = direct_id
        assert_true(target_id in review_text, f"{target_id} 没有进入待写清单")
        set_caption_in_review(target_id, TEST_CAPTION)
        run([PY, str(ROOT / "tools" / "read_review.py")])
        caption_entry = catalog_map(read_json(CATALOG))[target_id]
        assert_true(caption_entry["caption"] == TEST_CAPTION, "说明没有写回台账")
        assert_true(caption_entry["status"] == "published", "写回说明后状态不是 published")
        generated = read_json(GENERATED)
        assert_true(generated_map(generated)[target_id]["caption"] == TEST_CAPTION, "网站数据没有拿到说明")
        steps.append("待写清单与写回：通过")

        print("\n=== 11. Next 静态构建（含新二级分类） ===")
        npm_run()
        new_section = section_by_name(read_json(GENERATED), "travel", "自测城")
        assert_true(new_section is not None, "构建前找不到自测城分类")
        page = ROOT / "out" / "album" / "travel" / new_section["key"] / "index.html"
        assert_true(page.exists(), f"新二级分类页面没有生成：{page}")
        steps.append("Next 静态构建：通过")

        print("\n=== 12. GitHub Pages 子路径构建 ===")
        env = os.environ.copy()
        env["NEXT_PUBLIC_BASE_PATH"] = "/LoveStory"
        npm_run(env=env, quiet=True)
        index = (ROOT / "out" / "index.html").read_text(encoding="utf-8", errors="replace")
        section_page = page.read_text(encoding="utf-8", errors="replace")
        assert_true("/LoveStory/photos/" in index, "子路径构建没有带 /LoveStory/photos")
        assert_true("/LoveStory/album/travel/" in index, "子路径相册链接不对")
        assert_true("/LoveStory/photos/" in section_page, "二级分类页没有带子路径照片")
        steps.append("GitHub Pages 子路径构建：通过")

        print("\n=== 13. 本地 HTTP 预览 ===")
        server = subprocess.Popen(
            [PY, "-m", "http.server", "8099", "--directory", str(ROOT / "out")],
            cwd=str(ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            assert_true(wait_http("http://127.0.0.1:8099/") == 200, "首页不是 200")
            section_url = (
                f"http://127.0.0.1:8099/album/travel/{new_section['key']}/"
            )
            assert_true(wait_http(section_url) == 200, "新二级分类页不是 200")
            photo_id = direct_id
            photo_url = f"http://127.0.0.1:8099/photos/{photo_id}.jpg"
            assert_true(wait_http(photo_url) == 200, "照片不是 200")
        finally:
            server.terminate()
            server.wait(timeout=10)
        steps.append("本地 HTTP 预览：通过")

        print("\n=== 14. 推到本地 bare 仓库 ===")
        bare_repo.mkdir(parents=True, exist_ok=True)
        run([str(GIT), "init", "--bare", str(bare_repo)])
        run([str(GIT), "remote", "add", "selftest", str(bare_repo)])
        remote_added = True
        run([str(GIT), "push", "selftest", "HEAD:refs/heads/main"])
        pushed = run(
            [str(GIT), "--git-dir", str(bare_repo), "rev-parse", "refs/heads/main"],
            quiet=True,
        ).strip()
        assert_true(bool(pushed), "bare 仓库没有收到提交")
        steps.append("本地 bare 仓库推送：通过")

        print("\n=== 15. 清理并回到真实台账 ===")
        # 清理会恢复 catalog/review、删除测试图，并重建一次。
        cleanup(
            backup_dir,
            baseline_ids,
            test_ids,
            review_backup,
            remote_added,
            bare_repo,
        )
        remote_added = False
        cleanup_done = True

        final_catalog = read_json(CATALOG)
        final_generated = read_json(GENERATED)
        assert_true(len(catalog_map(final_catalog)) == 13, "清理后不是 13 张")
        assert_true(len(final_generated["albums"]) == 6, "清理后不是 6 个相册")
        assert_true(
            len(final_generated["sections"]) == len(baseline_generated["sections"]),
            "清理后二级分类数量没有回到基线",
        )

        print("\n=== 16. 最终构建 ===")
        npm_run(quiet=True)
        steps.append("最终构建：通过")

        report = {
            "ok": True,
            "startedAt": datetime.fromtimestamp(started).isoformat(timespec="seconds"),
            "finishedAt": datetime.now().isoformat(timespec="seconds"),
            "baselinePhotos": len(baseline_ids),
            "finalPhotos": len(catalog_map(final_catalog)),
            "steps": steps,
        }
        (LOGS / "selftest-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print("\n全部通过：")
        for step in steps:
            print("  ✓", step)
        print(f"\n报告：{LOGS / 'selftest-report.json'}")
        return 0

    finally:
        # 如果中途失败，也要尽量把真实台账恢复。
        if not cleanup_done:
            try:
                cleanup(
                    backup_dir,
                    baseline_ids,
                    test_ids,
                    review_backup,
                    remote_added,
                    bare_repo,
                )
            except Exception as exc:  # noqa: BLE001
                print(f"[cleanup-error] {exc}")


if __name__ == "__main__":
    raise SystemExit(main())
