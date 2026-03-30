@echo off
chcp 65001 >nul
echo ========================================================
echo    启动开发服务器
echo ========================================================
echo.

cd /d "%~dp0.."

set PORT=5000

echo 正在启动开发服务器，端口: %PORT%
echo.

set PORT=%PORT%
pnpm tsx watch src/server.ts
