@echo off
chcp 65001 >nul
echo ========================================================
echo    设置本地后端
echo ========================================================
echo.

cd /d "%~dp0"

REM 检查后端目录
if not exist "backend" (
    echo 错误：后端目录不存在
    pause
    exit /b 1
)

cd backend

REM 检查Python
echo 检查Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：未找到Python，请先安装Python
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo Python 版本: %PYTHON_VERSION%
echo.

REM 检查pip
echo 检查pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo 错误：未找到pip，请先安装pip
    pause
    exit /b 1
)
echo pip 已就绪
echo.

REM 创建虚拟环境
echo 创建Python虚拟环境...
if exist "venv" (
    echo 虚拟环境已存在，跳过创建
) else (
    python -m venv venv
    if errorlevel 1 (
        echo 错误：虚拟环境创建失败
        pause
        exit /b 1
    )
    echo 虚拟环境创建成功
)
echo.

REM 激活虚拟环境
echo 激活虚拟环境...
call venv\Scripts\activate
if errorlevel 1 (
    echo 错误：虚拟环境激活失败
    pause
    exit /b 1
)
echo 虚拟环境已激活
echo.

REM 升级pip
echo 升级pip...
pip install --upgrade pip -q
echo pip已升级
echo.

REM 安装依赖
echo 安装Python依赖...
if exist "requirements.txt" (
    echo 正在安装，请稍候...
    pip install -r requirements.txt -q
    if errorlevel 1 (
        echo requirements.txt安装失败，尝试安装核心包...
        pip install fastapi uvicorn python-dotenv httpx -q
        if errorlevel 1 (
            echo 错误：依赖安装失败
            pause
            exit /b 1
        )
        echo 核心包安装成功
    ) else (
        echo 依赖安装成功
    )
) else (
    echo 未找到requirements.txt，安装核心包...
    pip install fastapi uvicorn python-dotenv httpx -q
    if errorlevel 1 (
        echo 错误：依赖安装失败
        pause
        exit /b 1
    )
    echo 核心包安装成功
)
echo.

echo ========================================================
echo    后端设置完成！
echo ========================================================
echo.
echo 启动后端的命令：
echo.
echo   cd backend
echo   venv\Scripts\activate
echo   python main.py
echo.
echo 或使用uvicorn：
echo.
echo   cd backend
echo   venv\Scripts\activate
echo   uvicorn main:app --reload --host 0.0.0.0 --port 8080
echo.
echo 访问API文档：
echo   http://localhost:8080/docs
echo.
pause
