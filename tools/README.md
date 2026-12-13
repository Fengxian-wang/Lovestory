# tools

已落地：

- `build_site.py`：全库扫描、SHA256 对账、编号、缩略图、按文件夹分类、写 catalog、生成网站数据。
- `make_review.py`：从 catalog 选最多 20 张没写说明的照片，生成 `review/待写.md`。
- `read_review.py`：读取 `review/待写.md` 里填了字的条目，写回 catalog，并重建网站数据。
- `selftest.py`：本地全链路自测；模拟入库、重复、损坏、改名、换相册、删除恢复、写说明、构建、预览和本地 Git 推送，结束后恢复真实台账。
- `prepare_simulation.py`：早期的少量照片模拟脚本，现已被 `selftest.py` 覆盖。

还没做：

- `publish.py`：生成 Pages 构建、提交、推送。推送前需要 `credentials/github.token` 和 remote。

注意：`build_site.py` 会移动原图、写 `catalog.json`，不是只读扫描。运行前先确认 `00_Inbox` 里的照片是准备入库的。
