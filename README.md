# LoveStory

两个人的照片墙。这个文件夹同时是网站工程和照片工作区，整个目录可以搬到新电脑继续用。

现在的首页是 6 张相册卡：

`拾光而行`、`良辰吉日`、`走走停停`、`柴米油盐`、`岁岁年年`、`此心安处`。

点进去是照片墙，点照片开灯箱。原 LikeGirl 的留言板、文章、礼物墙、关于页已经移到 `02_备份/legacy_routes_20261213/`，不参与构建。

## 先看

- `操作手册.md`：日常怎么说、Agent 怎么做。
- `standards.md`：相册边界、写话语气、Agent 权限。
- `catalog.json`：照片台账。
- `app/`、`components/`、`content/`、`public/`：Next.js 网站源码。
- `00_Inbox/`：新照片先放这里。
- `01_照片库/`：原图按相册存放。
- `public/photos/`：网站用的压缩派生图。
- `credentials/`：GitHub 推送凭证，已被 `.gitignore` 排除。
- `bin/git/`：绿色便携 Git，不写系统 PATH。

## 本地四个动作

```powershell
py -3 tools\build_site.py    # 扫描、编号、分类、生成网页数据
py -3 tools\make_review.py   # 生成 review\待写.md
py -3 tools\read_review.py   # 把写好的说明写回台账
.\预览网站.bat                # 本地预览
```

## 全链路自测

```powershell
py -3 tools\selftest.py
```

会在真实目录里模拟新照片、直接投放、新相册、重复件、HEIC、损坏图、改名、换相册、删除恢复、同路径换图、写说明、静态构建、Pages 子路径、本地预览和本地 Git 推送，结束后恢复 13 张真实台账。报告在 `logs/selftest-report.json`。

## 本地预览

双击 `预览网站.bat`，会打开 `http://127.0.0.1:8080/`。

只想重新构建，双击 `构建静态站.bat`，输出在 `out/`。

## 发布

GitHub Actions 已经放在 `.github/workflows/deploy.yml`。推送到 `main` 后自动构建并发布 Pages。

如果仓库名是 `LoveStory`，构建会自动加 `/LoveStory` 子路径；如果是 `<用户名>.github.io`，则不加。图片路径已经按 `basePath` 处理。

**注意：GitHub Pages 免费方案对应公开仓库，`public/photos/` 里的照片会公开。** 不想公开就先不要推送，具体看 `GitHub发布说明.md`。

## 重要

- 原图不要提交到 GitHub；只提交 `public/photos/` 里的压缩图。
- 不要手动改 `catalog.json`；让脚本改。
- 不要为了分类复制照片；只移动。
- `credentials/`、`00_Inbox/`、`01_照片库/`、`review/`、`thumbnails/`、`logs/` 都不进 Git。
