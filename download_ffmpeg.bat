@echo off
chcp 65001 >nul
echo ============================================================
echo FFmpeg 自动下载脚本
echo ============================================================
echo.

:: 检查 ffmpeg 是否已存在
if exist "ffmpeg\bin\ffmpeg.exe" (
    echo ✓ FFmpeg 已存在，无需下载
    echo.
    pause
    exit /b 0
)

echo [1/3] 准备下载 FFmpeg...
echo.
echo 下载地址: https://www.gyan.dev/ffmpeg/builds/
echo 文件大小: 约 80MB
echo.

set FFMPEG_URL=https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip
set DOWNLOAD_FILE=ffmpeg-essentials.zip

echo 正在使用 PowerShell 下载，请稍候...
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%FFMPEG_URL%' -OutFile '%DOWNLOAD_FILE%' -UseBasicParsing}"

if errorlevel 1 (
    echo.
    echo ✗ 下载失败！
    echo.
    echo 请手动下载：
    echo 1. 访问 https://www.gyan.dev/ffmpeg/builds/
    echo 2. 下载 "ffmpeg-release-essentials.zip"
    echo 3. 解压后将 ffmpeg-xxx-essentials_build 文件夹重命名为 "ffmpeg"
    echo 4. 放在本脚本同目录下
    echo.
    pause
    exit /b 1
)

echo.
echo [2/3] 解压 FFmpeg...

:: 检查是否有 7-Zip
where 7z >nul 2>&1
if not errorlevel 1 (
    7z x "%DOWNLOAD_FILE%" -o. -y
    goto :extract_done
)

:: 使用 PowerShell 解压
powershell -Command "& {Expand-Archive -Path '%DOWNLOAD_FILE%' -DestinationPath '.' -Force}"

:extract_done

echo.
echo [3/3] 整理文件结构...

:: 查找解压后的文件夹
for /d %%i in (ffmpeg-*-essentials_build) do (
    if exist "%%i\bin\ffmpeg.exe" (
        echo 找到 FFmpeg: %%i
        if exist "ffmpeg" rmdir /s /q ffmpeg
        rename "%%i" ffmpeg
        goto :cleanup
    )
)

echo ✗ 未找到 ffmpeg.exe，解压可能失败
pause
exit /b 1

:cleanup
echo.
echo 清理临时文件...
del /f /q "%DOWNLOAD_FILE%"

echo.
echo ============================================================
echo ✓ FFmpeg 下载并配置完成！
echo.
echo 安装位置: %CD%\ffmpeg\bin\ffmpeg.exe
echo ============================================================
echo.
pause
