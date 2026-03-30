@echo off
chcp 65001 >nul
echo =======================================
echo   QQ智能助手 - 本地模式
echo =======================================
echo.

REM 检查当前目录
if not exist "package.json" (
    echo 错误：请在项目根目录运行此脚本
    echo   例如: cd C:\Users\13474\Desktop\projects
    pause
    exit /b 1
)

REM 显示菜单
:menu
echo 请选择要启动的模式：
echo.
echo   1) 仅启动前端（预览界面）
echo   2) 前端 + 后端（完整API）
echo   3) 查看部署文档
echo   4) 退出
echo.
set /p choice=请输入选项 (1-4): 

if "%choice%"=="1" goto frontend
if "%choice%"=="2" goto full
if "%choice%"=="3" goto docs
if "%choice%"=="4" goto exit

echo 无效选项
goto menu

:frontend
echo.
echo 启动前端...
echo.
echo 访问地址: http://localhost:5000
echo 提示: 按 Ctrl+C 停止
echo.
call scripts\dev.bat
goto end

:full
echo.
echo 启动前端 + 后端...
echo.

REM 检查后端是否存在
if not exist "backend" (
    echo 错误：后端目录不存在，请先运行 setup-local-backend.bat
    pause
    exit /b 1
)

REM 检查Python虚拟环境
if not exist "backend\venv" (
    echo 警告：Python虚拟环境不存在，请先运行 setup-local-backend.bat
    pause
    exit /b 1
)

echo.
echo 后端API: http://localhost:8080/docs
echo 前端界面: http://localhost:5000
echo.
echo 提示：需要打开两个终端分别运行
echo.
echo 终端1 - 运行后端:
echo   cd backend
echo   venv\Scripts\activate
echo   python main.py
echo.
echo 终端2 - 运行前端:
echo   call scripts\dev.bat
echo.
echo 按任意键打开说明文档...
pause >nul
type FULL_LOCAL_SETUP.md
goto end

:docs
echo.
echo 查看详细部署文档...
echo.
type FULL_LOCAL_SETUP.md
pause
goto menu

:exit
echo.
echo 再见！
exit /b 0

:end
