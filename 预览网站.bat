@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "out\index.html" (
  echo 还没有构建，正在构建静态站...
  call npm run build
  if errorlevel 1 pause & exit /b 1
)
start "" http://127.0.0.1:8080/
py -3 -m http.server 8080 --directory "out"
