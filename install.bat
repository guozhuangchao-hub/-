@echo off
REM =============================================
REM  抖音下载器 — 一键安装脚本 (Windows)
REM  适用于 Windows 10/11 x64
REM  自动安装 Python 3 + yt-dlp + 启动图形界面
REM =============================================
title 抖音下载器 — 一键安装
cd /d "%~dp0"

echo.
echo  ╔════════════════════════════════════╗
echo  ║      抖音下载器 v1.0              ║
echo  ║   一键安装启动                     ║
echo  ╚════════════════════════════════════╝
echo.
echo  本工具会自动检测/安装以下软件：
echo    · Python 3（如未安装）
echo    · yt-dlp（视频下载引擎）
echo    · 图形界面下载器
echo.

REM ─── 1. 检测 Python ───
echo [1/3] 检测 Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo → 未检测到 Python，准备自动安装...
    echo   正在从官网下载 Python 安装包...
    powershell -Command "& {Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.9/python-3.12.9-amd64.exe' -OutFile '%TEMP%\python-installer.exe'}"
    if %errorlevel% neq 0 (
        echo ❌ 下载失败，请手动下载安装：
        echo   https://www.python.org/downloads/
        echo   安装时勾选 "Add Python to PATH"
        pause
        exit /b 1
    )
    echo → 正在静默安装 Python...
    start /wait "" "%TEMP%\python-installer.exe" /quiet InstallAllUsers=0 PrependPath=1 Include_test=0
    echo → Python 安装完成
    REM 刷新 PATH
    for /f "tokens=*" %%i in ('python -c "import sys; print(sys.exec_prefix)"') do set PYTHON_DIR=%%i
    set PATH=%PYTHON_DIR%;%PYTHON_DIR%\Scripts;%PATH%
) else (
    echo ✓ Python 已检测到
)

REM ─── 2. 安装 yt-dlp ───
echo [2/3] 安装/更新 yt-dlp...
pip install yt-dlp --quiet 2>nul
if %errorlevel% equ 0 (
    echo ✓ yt-dlp 就绪
) else (
    echo ⚠  pip 安装失败，尝试直接下载 exe...
    powershell -Command "& {Invoke-WebRequest -Uri 'https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe' -OutFile 'yt-dlp.exe'}"
    if %errorlevel% neq 0 (
        echo ❌ 安装失败，请手动安装：pip install yt-dlp
        pause
        exit /b 1
    )
    echo ✓ yt-dlp.exe 已下载
)

REM ─── 3. 启动图形界面 ───
echo [3/3] 启动图形界面...
echo.
start "" python "%~dp0douyin_dl_gui.py"

echo ✓ 启动完成
echo.
echo  如果窗口没有自动弹出，请检查防火墙或双击 douyin_dl_gui.py 手动启动
echo.
pause
