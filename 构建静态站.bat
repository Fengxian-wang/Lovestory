@echo off
chcp 65001 >nul
cd /d "%~dp0"
call npm run build
if errorlevel 1 (
  echo 构建失败，请看上面的错误。
) else (
  echo 构建完成，静态文件在 out\ 目录。
)
pause
