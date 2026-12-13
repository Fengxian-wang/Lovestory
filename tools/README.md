# tools

后续放这些脚本：

- `scan.py`：全库扫描、哈希、编号、缩略图、对账，只读，输出 plan。
- `apply.py`：按 plan 移动/改名/写 catalog，带 journal 和回滚。
- `make_review.py`：从 catalog 选 20 张，生成 review MD。
- `read_review.py`：读取用户填写的 MD，写入 catalog。
- `publish.py`：生成网站数据、提交、推送。

在脚本落地前，不要手动移动 `catalog.json` 里的照片。
