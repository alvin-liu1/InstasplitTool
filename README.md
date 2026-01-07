# 影石全景媒体拆分工具 (InstaSplit Tool)

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.7+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

一款高效的 Insta360 全景相机媒体处理工具，支持视频拆分和照片转换

</div>

## ✨ 功能特性

- 📹 **视频拆分**：将 `.insv` 双轨道全景视频拆分为两个独立的 MP4 文件
- 📷 **照片转换**：将 `.insp` 全景照片转换为标准 JPG 格式
- ⚡ **并行处理**：支持多线程并行拆分，显著提升处理速度
- 🔄 **批量处理**：自动处理整个目录下的所有媒体文件
- 📊 **进度显示**：实时显示处理进度、剩余时间和统计信息
- 🚀 **快速无损**：采用直接复制模式，不重新编码，速度快且无质量损失

## 🎯 适用设备

- Insta360 X4
- Insta360 X3
- 其他生成 `.insv` 和 `.insp` 格式的 Insta360 设备

## 📥 安装使用

### 方式一：直接下载可执行文件（推荐）

1. 从 [Releases](https://github.com/yourusername/InstasplitTool/releases) 下载最新版本
2. 解压到任意目录
3. 首次使用：运行 `download_ffmpeg.bat` 下载 FFmpeg（一次性，约 80MB）
4. 双击 `影石全景媒体拆分工具.exe` 开始使用

### 方式二：从源码运行

```bash
# 克隆仓库
git clone https://github.com/yourusername/InstasplitTool.git
cd InstasplitTool

# 安装 FFmpeg（Windows）
download_ffmpeg.bat

# 或者手动安装 FFmpeg 并确保在系统 PATH 中

# 运行程序
python split_insta360_media_final.py
```

## 📖 使用说明

1. **启动程序**
   - 双击运行 `影石全景媒体拆分工具.exe`

2. **输入媒体路径**
   - 输入包含 `.insv` 或 `.insp` 文件的目录路径
   - 或直接拖拽文件夹到窗口

3. **自动处理**
   - 程序会自动扫描并处理所有媒体文件
   - 显示实时进度和预计剩余时间

4. **查看结果**
   - 处理完成的文件保存在 `output/` 目录下
   - 视频保存在 `output/video/`
   - 照片保存在 `output/photo/`

## 📁 输出文件命名规则

### 视频拆分
输入：`VID_20260107_123456.insv`

输出：
- `VID_20260107_123456_0.mp4` - 第一个镜头
- `VID_20260107_123456_1.mp4` - 第二个镜头

### 照片转换
输入：`IMG_20260107_123456.insp`

输出：
- `IMG_20260107_123456.jpg`

## 🛠️ 开发者指南

### 构建可执行文件

#### 一键打包（推荐）
```bash
build_all_in_one.bat
```

这个脚本会：
1. ✅ 检查 Python 环境
2. ✅ 安装 PyInstaller
3. ✅ 清理旧文件
4. ✅ 打包程序为 EXE
5. ✅ 询问是否自动下载 FFmpeg
6. ✅ 创建完整的发布包

#### 手动打包
```bash
# 仅打包 EXE
build_exe.bat

# 使用自定义 spec 文件
pyinstaller 影石全景图像拆分工具.spec
```

### 项目结构

```
InstasplitTool/
├── split_insta360_media_final.py  # 主程序源代码
├── 影石全景图像拆分工具.spec      # PyInstaller 配置文件
├── build_all_in_one.bat            # 一键打包脚本
├── build_exe.bat                   # 仅打包 EXE 脚本
├── download_ffmpeg.bat             # FFmpeg 下载脚本
├── README.md                       # 项目说明文档
├── 使用说明.txt                    # 用户使用手册
└── release/                        # 发布目录（打包后生成）
    ├── 影石全景媒体拆分工具.exe
    ├── download_ffmpeg.bat
    └── ffmpeg/                     # FFmpeg 依赖
```

### 技术实现

#### 视频拆分原理
使用 FFmpeg 的 `-map` 参数提取不同视频轨道：

```bash
# 提取轨道 0（镜头 1）
ffmpeg -i input.insv -map 0:v:0 -c:v copy -map 0:a? -c:a copy output_0.mp4

# 提取轨道 1（镜头 2）
ffmpeg -i input.insv -map 0:v:1 -c:v copy -map 0:a? -c:a copy output_1.mp4
```

- `-map 0:v:0`：选择第一个视频轨道
- `-c:v copy`：直接复制视频流，不重新编码
- `-map 0:a?`：复制音频轨道（如果存在）
- `-c:a copy`：直接复制音频流

#### 并行处理
使用 Python 的 `ThreadPoolExecutor` 实现双轨道并行拆分，大幅提升处理速度。

## 🔧 依赖项

- Python 3.7+
- FFmpeg（会自动下载或使用系统已安装版本）
- PyInstaller（仅打包时需要）

## 📊 性能表现

- 处理速度：每分钟视频约需 5-10 秒（取决于磁盘速度）
- 无质量损失：采用直接复制模式，不重新编码
- 内存占用：低于 100MB
- 磁盘空间：拆分后文件总大小接近原文件

## ❓ 常见问题

### Q: 提示"未找到 ffmpeg"
A: 运行 `download_ffmpeg.bat` 自动下载，或确保 ffmpeg 在系统 PATH 中

### Q: 拆分后的视频无法播放
A: 原始 `.insv` 文件可能已损坏，请用 VLC 等播放器测试原文件

### Q: 处理速度很慢
A: 本工具使用直接复制模式（不重编码），速度主要受磁盘读写速度影响

### Q: 杀毒软件误报
A: 这是 PyInstaller 打包的 EXE 常见问题，请添加信任或从源码运行

## 📝 更新日志

### v1.0.0 (2026-01-07)
- ✨ 初始版本发布
- ✅ 支持 .insv 视频拆分
- ✅ 支持 .insp 照片转换
- ✅ 并行处理提升性能
- ✅ 友好的进度显示界面

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

- GitHub Issues: [提交问题](https://github.com/yourusername/InstasplitTool/issues)

## ⭐ Star History

如果这个项目对你有帮助，请给个 Star ⭐

---

<div align="center">
Made with ❤️ for Insta360 users
</div>
