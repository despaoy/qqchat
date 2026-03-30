@echo off
chcp 65001 >nul
echo ========================================================
echo    构建项目
echo ========================================================
echo.

cd /d "%~dp0.."

echo 正在安装依赖...
pnpm install --prefer-frozen-lockfile --prefer-offline --loglevel debug --reporter=append-only

echo.
echo 正在构建 Next.js 项目...
pnpm next build

echo.
echo 正在打包服务器...
pnpm tsup src/server.ts --format cjs --platform node --target node20 --outDir dist --no-splitting --no-minify

echo.
echo ========================================================
echo    构建完成！
echo ========================================================
