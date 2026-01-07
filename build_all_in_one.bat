@echo off
chcp 65001 >nul
echo ============================================================
echo 影石全景媒体拆分工具 - 一键打包脚本
echo (包含 FFmpeg 自动下载)
echo ============================================================
echo.

:: 1. 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ 错误: 未找到 Python!
    echo 请先安装 Python 3.7 或更高版本
    pause
    exit /b 1
)
echo ✓ Python 已安装

:: 2. 安装 PyInstaller
echo.
echo [1/5] 检查打包工具...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo 正在安装 PyInstaller...
    pip install pyinstaller
)
echo ✓ PyInstaller 已就绪

:: 3. 清理旧文件
echo.
echo [2/5] 清理旧的构建文件...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "release" rmdir /s /q release
if exist "影石全景图像拆分工具.spec" del /f /q "影石全景图像拆分工具.spec"

:: 4. 打包程序
echo.
echo [3/5] 打包程序为 EXE...
pyinstaller --onefile ^
    --name "影石全景媒体拆分工具" ^
    --console ^
    --icon=NONE ^
    --clean ^
    split_insta360_media_final.py

if errorlevel 1 (
    echo ✗ 打包失败！
    pause
    exit /b 1
)
echo ✓ 程序打包完成

:: 5. 创建发布目录
echo.
echo [4/5] 创建发布目录...
mkdir release
copy "dist\影石全景媒体拆分工具.exe" "release\" >nul
copy "使用说明.txt" "release\" >nul
copy "download_ffmpeg.bat" "release\" >nul

:: 6. 下载 FFmpeg
echo.
echo [5/5] 准备 FFmpeg...
echo.
choice /C YN /M "是否立即下载 FFmpeg (约80MB)？[Y-是 N-否，稍后手动下载]"
if errorlevel 2 goto :skip_download

cd release
call download_ffmpeg.bat
cd ..

:skip_download

:: 7. 完成
echo.
echo ============================================================
echo ✓✓✓ 打包完成！✓✓✓
echo ============================================================
echo.
echo 📁 发布文件位置: release\
echo.
if exist "release\ffmpeg\bin\ffmpeg.exe" (
    echo ✓ FFmpeg 已包含，用户可直接使用
) else (
    echo ⚠ FFmpeg 未下载，有两种方式提供给用户：
    echo   方式1: 进入 release 目录，运行 download_ffmpeg.bat
    echo   方式2: 手动下载 ffmpeg 并放入 release\ffmpeg\ 目录
)
echo.
echo 📦 分发步骤:
echo   1. 将 release 文件夹打包成 ZIP
echo   2. 发送给用户
echo   3. 用户解压后直接双击运行 "影石全景媒体拆分工具.exe"
echo.
echo ============================================================
pause
