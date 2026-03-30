@echo off
chcp 65001 >nul
echo ========================================================
echo    QQ智能助手 - 启动 NoneBot2 机器人
echo ========================================================
echo.

cd /d "%~dp0"

echo [1/3] 检查虚拟环境...
if not exist "venv" (
    echo 虚拟环境不存在，正在创建...
    py -m venv venv
)

echo [2/3] 激活虚拟环境...
call venv\Scripts\activate

echo [3/3] 安装依赖...
pip install -r requirements.txt

echo.
echo ========================================================
echo    启动 NoneBot2 机器人
echo ========================================================
echo.

set ENV_FILE=.env.bot
if exist "%ENV_FILE%" (
    echo 使用配置文件: %ENV_FILE%
    echo.
)

python bot.py

pause
