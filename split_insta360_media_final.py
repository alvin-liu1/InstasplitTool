#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
影石全景媒体拆分工具
支持视频(.insv)拆分和照片(.insp)转换
适用于 Insta360 X4 及类似设备

Author: InstasplitTool
Version: 1.0.0
License: MIT
"""

import os
import subprocess
import sys
import time
import shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Tuple, List, Optional


def get_ffmpeg_path() -> str:
    """
    获取ffmpeg路径（从临时目录或系统PATH）

    Returns:
        str: ffmpeg可执行文件路径
    """
    if getattr(sys, 'frozen', False):
        temp_dir = Path(sys._MEIPASS) if hasattr(sys, '_MEIPASS') else Path(sys.executable).parent
        ffmpeg_exe = temp_dir / 'ffmpeg.exe'
        if ffmpeg_exe.exists():
            return str(ffmpeg_exe)
    return 'ffmpeg'


def check_ffmpeg() -> Tuple[bool, Optional[str]]:
    """
    检查ffmpeg是否可用

    Returns:
        Tuple[bool, Optional[str]]: (是否可用, ffmpeg路径)
    """
    ffmpeg_path = get_ffmpeg_path()
    try:
        subprocess.run(
            [ffmpeg_path, '-version'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        return True, ffmpeg_path
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False, None


def get_media_files(directory: Path) -> Tuple[List[Path], List[Path]]:
    """
    获取目录下所有媒体文件

    Args:
        directory: 媒体文件目录

    Returns:
        Tuple[List[Path], List[Path]]: (视频文件列表, 照片文件列表)
    """
    media_dir = Path(directory)
    if not media_dir.exists():
        print(f"错误: 目录不存在: {directory}")
        return [], []

    video_files = sorted(media_dir.glob('*.insv'))
    photo_files = sorted(media_dir.glob('*.insp'))

    return video_files, photo_files


def convert_photo(input_file: Path, output_dir: Path) -> Tuple[bool, bool, Optional[str]]:
    """
    转换照片文件 (.insp -> .jpg)

    Args:
        input_file: 输入照片文件路径
        output_dir: 输出目录

    Returns:
        Tuple[bool, bool, Optional[str]]: (成功, 跳过, 错误信息)
    """
    input_path = Path(input_file)
    base_name = input_path.stem
    output_file = output_dir / f"{base_name}.jpg"

    # 检查是否已存在
    if output_file.exists() and output_file.stat().st_size > 1024:
        return True, True, None

    try:
        # 直接复制并重命名为 .jpg
        shutil.copy2(input_path, output_file)
        return True, False, None
    except Exception as e:
        return False, False, str(e)


def extract_track(ffmpeg_path: str, input_file: Path, output_file: Path, track_id: int) -> Tuple[bool, int, Optional[str]]:
    """
    提取视频轨道

    Args:
        ffmpeg_path: ffmpeg可执行文件路径
        input_file: 输入视频文件
        output_file: 输出文件
        track_id: 轨道编号（0或1）

    Returns:
        Tuple[bool, int, Optional[str]]: (成功, 轨道ID, 错误信息)
    """
    cmd = [
        ffmpeg_path,
        '-hide_banner',
        '-loglevel', 'error',
        '-i', str(input_file),
        '-map', f'0:v:{track_id}',
        '-c:v', 'copy',
        '-map', '0:a?',
        '-c:a', 'copy',
        '-movflags', '+faststart',
        '-y',
        str(output_file)
    ]

    try:
        creation_flags = subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        result = subprocess.run(cmd,
                              stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE,
                              check=True,
                              creationflags=creation_flags)
        return True, track_id, None
    except subprocess.CalledProcessError as e:
        error_msg = e.stderr.decode('utf-8', errors='ignore') if e.stderr else str(e)
        return False, track_id, error_msg


def split_video_parallel(input_file: Path, output_dir: Path, ffmpeg_path: str) -> Tuple[bool, bool, Optional[str]]:
    """
    并行拆分双轨道视频

    Args:
        input_file: 输入视频文件路径
        output_dir: 输出目录
        ffmpeg_path: ffmpeg可执行文件路径

    Returns:
        Tuple[bool, bool, Optional[str]]: (成功, 跳过, 错误信息)
    """
    input_path = Path(input_file)
    base_name = input_path.stem
    track0_output = output_dir / f"{base_name}_0.mp4"
    track1_output = output_dir / f"{base_name}_1.mp4"

    # 检查是否已存在
    track0_exists = track0_output.exists() and track0_output.stat().st_size > 1024
    track1_exists = track1_output.exists() and track1_output.stat().st_size > 1024

    if track0_exists and track1_exists:
        return True, True, None

    # 并行提取两个轨道
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {
            executor.submit(extract_track, ffmpeg_path, input_path, track0_output, 0): 0,
            executor.submit(extract_track, ffmpeg_path, input_path, track1_output, 1): 1
        }

        results = {}
        for future in as_completed(futures):
            track_id = futures[future]
            success, tid, error_msg = future.result()
            results[tid] = (success, error_msg)

        if all(r[0] for r in results.values()):
            return True, False, None
        else:
            errors = [f"轨道{tid}: {msg}" for tid, (success, msg) in results.items() if not success]
            return False, False, "; ".join(errors)


def format_size(bytes_size: float) -> str:
    """
    格式化文件大小

    Args:
        bytes_size: 字节大小

    Returns:
        str: 格式化后的大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB"


def format_time(seconds: float) -> str:
    """
    格式化时间显示

    Args:
        seconds: 秒数

    Returns:
        str: 格式化后的时间字符串
    """
    if seconds < 60:
        return f"{seconds:.0f}秒"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}分{secs}秒"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}小时{minutes}分"


def main() -> None:
    """主函数"""
    print("=" * 60)
    print("影石全景媒体拆分工具 v1.0.0")
    print("支持视频(.insv)拆分 + 照片(.insp)转换")
    print("=" * 60)

    # 检查ffmpeg
    ffmpeg_available, ffmpeg_path = check_ffmpeg()
    if not ffmpeg_available:
        print("\n错误: 程序初始化失败")
        print("请联系开发者或重新下载程序")
        print("\n按任意键退出...")
        input()
        sys.exit(1)

    # 获取输入目录
    while True:
        media_input = input("\n请输入媒体文件或目录路径: ").strip()
        if media_input:
            media_input = media_input.strip('"').strip("'")
            input_path = Path(media_input)

            # 判断是文件还是目录
            if input_path.is_file():
                # 如果是文件，使用文件所在的目录
                media_path = input_path.parent
                print(f"✓ 检测到单个文件，将处理该文件所在目录: {media_path}")
                break
            elif input_path.is_dir():
                # 如果是目录，直接使用
                media_path = input_path
                break
            else:
                print(f"✗ 路径不存在，请重新输入")
        else:
            print("✗ 路径不能为空，请重新输入")

    # 创建输出目录结构
    output_base = media_path / 'output'
    output_video = output_base / 'video'
    output_photo = output_base / 'photo'

    output_base.mkdir(exist_ok=True)
    output_video.mkdir(exist_ok=True)
    output_photo.mkdir(exist_ok=True)

    print(f"\n✓ 输出目录:")
    print(f"  视频 → {output_video}")
    print(f"  照片 → {output_photo}")

    # 扫描媒体文件
    print(f"\n正在扫描...")
    video_files, photo_files = get_media_files(media_path)

    if not video_files and not photo_files:
        print(f"✗ 未找到任何媒体文件 (.insv 或 .insp)")
        print("\n按任意键退出...")
        input()
        sys.exit(0)

    # 显示文件统计
    print(f"\n发现文件:")
    if video_files:
        video_size = sum(vf.stat().st_size for vf in video_files)
        print(f"  📹 视频: {len(video_files)} 个 ({format_size(video_size)})")
    if photo_files:
        photo_size = sum(pf.stat().st_size for pf in photo_files)
        print(f"  📷 照片: {len(photo_files)} 个 ({format_size(photo_size)})")

    # 显示详细列表
    if video_files:
        print(f"\n视频文件:")
        for i, vf in enumerate(video_files[:5], 1):  # 只显示前5个
            print(f"  {i}. {vf.name} ({format_size(vf.stat().st_size)})")
        if len(video_files) > 5:
            print(f"  ... 还有 {len(video_files) - 5} 个视频")

    if photo_files:
        print(f"\n照片文件:")
        for i, pf in enumerate(photo_files[:5], 1):
            print(f"  {i}. {pf.name} ({format_size(pf.stat().st_size)})")
        if len(photo_files) > 5:
            print(f"  ... 还有 {len(photo_files) - 5} 张照片")

    # 自动开始处理
    print("\n" + "=" * 60)
    print("开始自动处理...")
    print("=" * 60)

    total_files = len(video_files) + len(photo_files)
    processed = 0
    success_count = 0
    skip_count = 0
    fail_count = 0
    start_time = time.time()

    # 处理照片
    if photo_files:
        print(f"\n📷 正在处理照片 ({len(photo_files)} 张)...\n")

        for i, photo_file in enumerate(photo_files, 1):
            processed += 1
            progress = processed / total_files * 100
            bar_length = 30
            filled = int(bar_length * processed / total_files)
            bar = '█' * filled + '░' * (bar_length - filled)

            print(f"[{bar}] {progress:.0f}% ({processed}/{total_files})")
            print(f"转换: {photo_file.name}")

            success, skipped, error_msg = convert_photo(photo_file, output_photo)

            if success:
                if skipped:
                    print(f"  ⊙ 已跳过（已存在）")
                    skip_count += 1
                else:
                    print(f"  ✓ 转换成功 → {photo_file.stem}.jpg")
                    success_count += 1
            else:
                print(f"  ✗ 失败: {error_msg}")
                fail_count += 1

            if processed < total_files:
                elapsed = time.time() - start_time
                avg_time = elapsed / processed
                estimated_remaining = avg_time * (total_files - processed)
                print(f"  已用: {format_time(elapsed)} | 预计剩余: {format_time(estimated_remaining)}\n")

    # 处理视频
    if video_files:
        print(f"\n📹 正在处理视频 ({len(video_files)} 个)...\n")

        for i, video_file in enumerate(video_files, 1):
            processed += 1
            progress = processed / total_files * 100
            bar_length = 30
            filled = int(bar_length * processed / total_files)
            bar = '█' * filled + '░' * (bar_length - filled)

            print(f"[{bar}] {progress:.0f}% ({processed}/{total_files})")
            print(f"拆分: {video_file.name}")

            success, skipped, error_msg = split_video_parallel(
                video_file,
                output_video,
                ffmpeg_path
            )

            if success:
                if skipped:
                    print(f"  ⊙ 已跳过（已存在）")
                    skip_count += 1
                else:
                    print(f"  ✓ 拆分成功 → {video_file.stem}_0.mp4 & {video_file.stem}_1.mp4")
                    success_count += 1
            else:
                print(f"  ✗ 失败: {error_msg}")
                fail_count += 1

            if processed < total_files:
                elapsed = time.time() - start_time
                avg_time = elapsed / processed
                estimated_remaining = avg_time * (total_files - processed)
                print(f"  已用: {format_time(elapsed)} | 预计剩余: {format_time(estimated_remaining)}\n")

    # 统计结果
    total_time = time.time() - start_time
    print("\n" + "=" * 60)
    print("处理完成!")
    print("=" * 60)
    print(f"✓ 成功: {success_count} 个")
    print(f"⊙ 跳过: {skip_count} 个")
    print(f"✗ 失败: {fail_count} 个")
    print(f"⏱ 总耗时: {format_time(total_time)}")

    if success_count > 0:
        avg_time = total_time / success_count
        print(f"📊 平均速度: {format_time(avg_time)}/文件")

    print(f"\n📁 输出位置:")
    if video_files:
        print(f"  视频: {output_video.absolute()}")
    if photo_files:
        print(f"  照片: {output_photo.absolute()}")
    print("=" * 60)
    print("\n按任意键退出...")
    input()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n用户中断操作")
        sys.exit(0)
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()
        print("\n按任意键退出...")
        input()
        sys.exit(1)
