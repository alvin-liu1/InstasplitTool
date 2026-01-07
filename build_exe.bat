@echo off
chcp 65001 >nul
echo ============================================================
echo 影石全景媒体拆分工具 - 打包脚本
echo ============================================================
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python!
    echo 请先安装 Python 3.7 或更高版本
    pause
    exit /b 1
)

echo [1/4] 检查依赖...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo 正在安装 PyInstaller...
    pip install pyinstaller
)

echo.
echo [2/4] 清理旧的构建文件...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "影石全景媒体拆分工具.spec" del /f /q "影石全景媒体拆分工具.spec"

echo.
echo [3/4] 使用 PyInstaller 打包...
pyinstaller --onefile ^
    --name "影石全景媒体拆分工具" ^
    --console ^
    --icon=NONE ^
    --clean ^
    split_insta360_media_final.py

if errorlevel 1 (
    echo.
    echo 打包失败！
    pause
    exit /b 1
)

echo.
echo [4/4] 整理输出文件...
if not exist "release" mkdir release
copy "dist\影石全景媒体拆分工具.exe" "release\" >nul
copy "使用说明.txt" "release\" >nul 2>&1
copy "download_ffmpeg.bat" "release\" >nul 2>&1

echo.
echo ============================================================
echo 打包完成！
echo.
echo 输出位置: release\
echo   - 影石全景媒体拆分工具.exe (主程序)
echo   - download_ffmpeg.bat (FFmpeg下载脚本)
echo   - 使用说明.txt
echo.
echo 下一步:
echo 1. 运行 download_ffmpeg.bat 下载 FFmpeg (首次使用)
echo 2. 或手动复制 ffmpeg 文件夹到 release 目录
echo 3. 将整个 release 文件夹打包给用户
echo ============================================================
echo.
pause
