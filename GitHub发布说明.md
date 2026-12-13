# GitHub 发布说明

## 先确认一件事：照片会公开

GitHub Pages 的免费方案对应公开仓库。仓库公开，`public/photos/` 里的照片就能被任何人访问。

- 如果这是给两个人自己看的照片墙，不要直接推到公开仓库。
- 如果愿意公开，再按下面的步骤做。
- 不想公开又想在线看，可以改用私密仓库 + 有权限的托管，或者只在本机预览。

## 1. 建仓库

在 GitHub 新建一个仓库：

- 仓库名：`LoveStory`
- 可见性：公开（确认上面的照片公开问题）
- 不要勾选自动生成 README，本地已经有

## 2. 放凭证

把细粒度 Personal Access Token 放到：

```text
credentials/github.token
```

权限只给目标仓库的 `Contents: Read and write`。这个目录不会进 Git。

## 3. 设置远程仓库

用项目自带的便携 Git：

```powershell
cd C:\Users\Administrator\Desktop\LoveStory
.\bin\git\cmd\git.exe remote add origin https://github.com/<你的用户名>/LoveStory.git
.\bin\git\cmd\git.exe push -u origin main
```

第一次推送时：

- 用户名：你的 GitHub 用户名
- 密码：粘贴 `github.token` 里的 token，不是 GitHub 登录密码

## 4. 打开 Pages

推送成功后，到仓库：

`Settings → Pages → Build and deployment → Source: GitHub Actions`

之后每次推 `main`，`.github/workflows/deploy.yml` 会自动构建并发布。

## 5. 路径规则

- 仓库名是 `LoveStory`：网站地址是 `https://<用户名>.github.io/LoveStory/`
- 仓库名是 `<用户名>.github.io`：网站地址是 `https://<用户名>.github.io/`

工作流会自动判断，不需要改代码。图片路径也已经按 `basePath` 处理过，普通项目仓库不会出现图片 404。

## 6. 推送前检查

```powershell
# 0. 全链路自测
py -3 tools\selftest.py

# 0.1 多照片批量验收
py -3 tools\batch_test.py

# 1. 本地构建
npm run build

# 2. 用 GitHub Pages 子路径再构建一次
$env:NEXT_PUBLIC_BASE_PATH='/LoveStory'
npm run build
Remove-Item Env:NEXT_PUBLIC_BASE_PATH
```

如果第二次构建通过，并且 `out/index.html` 里能看到 `/LoveStory/photos/...`，说明 Pages 路径没问题。

## 7. 现在还没做的事

- 还没有设置 remote。
- 还没有放 `credentials/github.token`。
- 还没有推送。

本地闭环跑通后，再处理这三件事。
