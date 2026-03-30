@echo off
chcp 65001 >nul
echo ========================================================
echo    准备项目依赖
echo ========================================================
echo.

cd /d "%~dp0.."

echo 正在安装依赖...
pnpm install --prefer-frozen-lockfile --prefer-offline --loglevel debug --reporter=append-only

echo.
echo ========================================================
echo    依赖安装完成！
echo ========================================================
