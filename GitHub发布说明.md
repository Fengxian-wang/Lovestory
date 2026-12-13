# GitHub 发布说明

## 1. 建仓库

在 GitHub 新建一个仓库，建议：

- 仓库名：`LoveStory`
- 可见性：公开（GitHub Pages 免费；照片墙本来就是给人看的）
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

工作流会自动判断，不需要改代码。
