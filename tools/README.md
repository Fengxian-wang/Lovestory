# tools

已落地：

- `build_site.py`：全库扫描、SHA256 对账、编号、缩略图、主相册 + 二级分类、合集和故事数据、写 catalog、生成网站数据。
- `migrate_template.py`：一次性迁移脚本，把旧版 13 张占位照片搬到新结构；已执行过，不需要反复运行。
- `make_review.py`：从 catalog 选最多 20 张没写说明的照片，生成 `review/待写.md`。
- `read_review.py`：读取 `review/待写.md` 里填了字的条目，写回 catalog，并重建网站数据。
- `selftest.py`：本地全链路自测；模拟入库、直接投放、空场景、重复、损坏、改名、换主相册/二级分类、删除恢复、写说明、构建、预览和本地 Git 推送，结束后恢复真实台账。
- `batch_test.py`：多照片批量验收；一次投放 9 张，覆盖已有场景、已有城市、已有日常主题、新城市、新主题、未分组、空的孩子周岁，验证批量说明、合集、故事页、构建和 HTTP，结束后恢复 13 张真实台账。`--keep` 可保留测试数据看页面，`--cleanup-only` 负责清理。
- `prepare_simulation.py`：早期的少量照片模拟脚本，现已被 `selftest.py` 覆盖。

还没做：

- `publish.py`：生成 Pages 构建、提交、推送。推送前需要 `credentials/github.token` 和 remote。

注意：`build_site.py` 会移动原图、写 `catalog.json`，不是只读扫描。运行前先确认 `00_Inbox` 和 `01_照片库` 里的照片是准备入库的。
