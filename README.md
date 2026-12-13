# LoveStory

两个人的照片纪念墙。这个文件夹同时是网站工程和照片工作区，整个目录可以搬到新电脑继续用。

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

## 本地预览

双击 `预览网站.bat`，会打开 `http://127.0.0.1:8080/`。

只想重新构建，双击 `构建静态站.bat`，输出在 `out/`。

## 发布

GitHub Actions 已经放在 `.github/workflows/deploy.yml`。推送到 `main` 后自动构建并发布 Pages。

如果仓库名是 `LoveStory`，构建会自动加 `/LoveStory` 子路径；如果是 `<用户名>.github.io`，则不加。

## 重要

- 原图不要提交到 GitHub；只提交 `public/photos/` 里的压缩图。
- 不要手动改 `catalog.json`；让脚本改。
- 不要为了分类复制照片；只移动。
- `credentials/`、`00_Inbox/`、`01_照片库/`、`review/`、`thumbnails/`、`logs/` 都不进 Git。
