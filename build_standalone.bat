@echo off
chcp 65001 >nul
echo ============================================================
echo 影石X4视频拆分工具 - 单文件打包脚本（内置 FFmpeg）
echo ============================================================
echo.

:: 1. 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ 错误: 未找到 Python!
    pause
    exit /b 1
)
echo ✓ Python 已安装

:: 2. 检查本地 ffmpeg.exe
if not exist "ffmpeg.exe" (
    echo.
    echo ✗ 错误: 未找到 ffmpeg.exe
    echo 请将 ffmpeg.exe 复制到本目录下
    echo 或者指定 ffmpeg.exe 的路径
    echo.
    set /p ffmpeg_path="请输入 ffmpeg.exe 的完整路径（或直接回车取消）: "
    if "!ffmpeg_path!"=="" (
        pause
        exit /b 1
    )
    copy "!ffmpeg_path!" ffmpeg.exe >nul
)
echo ✓ FFmpeg 已就绪

:: 3. 安装 PyInstaller
echo.
echo [1/4] 检查打包工具...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo 正在安装 PyInstaller...
    pip install pyinstaller
)
echo ✓ PyInstaller 已就绪

:: 4. 清理旧文件
echo.
echo [2/4] 清理旧的构建文件...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "release" rmdir /s /q release
if exist "*.spec" del /f /q *.spec

:: 5. 打包（将 ffmpeg.exe 嵌入）
echo.
echo [3/4] 打包程序并嵌入 FFmpeg...
echo 这可能需要几分钟，请耐心等待...
pyinstaller --onefile ^
    --name "影石X4视频拆分工具" ^
    --add-binary "ffmpeg.exe;." ^
    --console ^
    --clean ^
    split_insta360_video.py

if errorlevel 1 (
    echo ✗ 打包失败！
    pause
    exit /b 1
)
echo ✓ 程序打包完成

:: 6. 创建发布目录
echo.
echo [4/4] 整理输出文件...
mkdir release
copy "dist\影石X4视频拆分工具.exe" "release\" >nul

:: 创建简化的使用说明
echo # 影石X4视频拆分工具 > release\使用说明.txt
echo. >> release\使用说明.txt
echo 1. 双击运行"影石X4视频拆分工具.exe" >> release\使用说明.txt
echo 2. 输入包含 .insv 文件的目录路径 >> release\使用说明.txt
echo 3. 确认后开始批量拆分 >> release\使用说明.txt
echo. >> release\使用说明.txt
echo 输出文件命名: 原文件名_0.mp4 和 原文件名_1.mp4 >> release\使用说明.txt

:: 7. 显示结果
echo.
echo ============================================================
echo ✓✓✓ 打包完成！✓✓✓
echo ============================================================
echo.
echo 📁 输出文件: release\影石X4视频拆分工具.exe
echo.
echo 📊 文件信息:
dir "release\影石X4视频拆分工具.exe" | findstr "影石"
echo.
echo ✨ 这是一个独立的 EXE 文件，FFmpeg 已内置
echo ✨ 用户无需安装任何依赖，直接双击即可使用
echo.
echo 📦 分发步骤:
echo   1. 将 release\影石X4视频拆分工具.exe 发送给用户
echo   2. 用户双击运行即可
echo.
echo ============================================================
pause
