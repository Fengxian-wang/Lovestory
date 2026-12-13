# LoveStory

两个人的照片纪念墙。这个文件夹同时是网站工程和照片工作区，整个目录可以搬到新电脑继续用。

## 先看

- `操作手册.md`：日常怎么说、Agent 怎么做。
- `standards.md`：相册边界、写话语气、Agent 权限。
- `catalog.json`：照片台账。
- `app/`、`components/`、`content/`、`public/`：Next.js 网站源码。
- `00_Inbox/`：新照片先放这里。
- `01_照片库/`：原图按相册存放。
- `credentials/`：GitHub 推送凭证，已被 `.gitignore` 排除。

## 重要

- 原图不要提交到 GitHub；只提交 `public/photos/` 里的压缩图。
- 不要手动改 `catalog.json`；让脚本改。
- 不要为了分类复制照片；只移动。
