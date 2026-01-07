# 影石X4视频拆分工具 - 打包说明

## 📦 打包步骤

### 1. 安装依赖
```bash
pip install pyinstaller
```

### 2. 运行打包脚本
双击运行 `build_exe.bat` 或在命令行执行：
```bash
build_exe.bat
```

### 3. 打包输出
打包成功后，会在 `release` 文件夹中生成：
- `影石X4视频拆分工具.exe` - 主程序

## 🔧 配置 ffmpeg

有两种方式让程序找到 ffmpeg：

### 方式1：捆绑 ffmpeg（推荐给用户）
1. 下载 ffmpeg Windows 版本：https://www.gyan.dev/ffmpeg/builds/
2. 解压后，将 `ffmpeg` 文件夹放在与 `影石X4视频拆分工具.exe` 同一目录
3. 目录结构应该是：
   ```
   release/
   ├── 影石X4视频拆分工具.exe
   └── ffmpeg/
       └── bin/
           └── ffmpeg.exe
   ```

### 方式2：使用系统 PATH 中的 ffmpeg
如果用户系统已经安装了 ffmpeg 并添加到 PATH 环境变量，程序会自动使用。

## 📝 分发给用户

打包后的文件夹结构：
```
影石X4视频拆分工具/
├── 影石X4视频拆分工具.exe
├── ffmpeg/
│   └── bin/
│       └── ffmpeg.exe
└── 使用说明.txt
```

将整个文件夹打包成 zip 给用户即可。

## ⚠️ 注意事项

- 如果打包后的 exe 太大，可以使用 UPX 压缩
- 程序会优先使用同目录下的 ffmpeg，其次才使用系统 PATH 中的
- Windows Defender 可能会误报，需要添加信任
