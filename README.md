# LoveStory

两个人的照片墙。这个文件夹同时是网站工程和照片工作区，整个目录可以搬到新电脑继续用。

首页 6 张卡：

| 卡片 | 里面是什么 |
|---|---|
| 拾光而行 | 所有照片，按年月时间轴排列 |
| 今日礼成 | 领证、婚礼、答谢宴、孩子周岁，以及以后新增的重大场景 |
| 走走停停 | 旅行城市，一城一册 |
| 柴米油盐 | 居住地日常，按主题分 |
| 岁岁年年 | 家人、朋友、大团圆的合照合集 |
| 此心安处 | 关于我们的故事页，两张照片加文字 |

点主相册先进入二级分类卡，再点进去才是照片墙；点照片开灯箱。原 LikeGirl 的留言板、文章、礼物墙、关于页已经移到 `02_备份/legacy_routes_20261213/`，不参与构建。

## 先看

- `操作手册.md`：日常怎么说、Agent 怎么做。
- `standards.md`：六个页面的边界、文件夹怎么放、写话语气。
- `catalog.json`：照片台账。
- `content/photos.generated.json`：脚本生成的网站数据，不要手改。
- `content/collections.json`：岁岁年年的合集名单。
- `content/about.json`：此心安处的故事文字。
- `app/`、`components/`、`content/`、`public/`：Next.js 网站源码。
- `00_Inbox/`：新照片入口。
- `01_照片库/`：原图按主相册和二级分类存放。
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

会在真实目录里模拟：Inbox 新照片进入场景、直接投放二级分类、新空场景、重复件、HEIC、损坏图、改名、换主相册/二级分类、删除恢复、从 Inbox 放回、同路径换图、写说明、静态构建、Pages 子路径、本地预览和本地 Git 推送，结束后恢复 13 张真实台账。报告在 `logs/selftest-report.json`。

上线前再跑一次多照片批量验收：

```powershell
py -3 tools\batch_test.py
```

一次投放 9 张，覆盖已有场景、已有城市、已有日常主题、新城市、新主题、主相册根目录“未分组”、空的孩子周岁，并验证批量待写清单、3 条说明写回、岁岁年年合集、此心安处故事页、Next 构建和本地 HTTP。跑完同样恢复 13 张真实台账，报告在 `logs/batch-test-report.json`。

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
