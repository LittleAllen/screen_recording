"""
FFmpeg 命令包裝器

提供螢幕錄製、音訊提取、字幕合併功能。
參考：research.md §1 FFmpeg X11 螢幕錄製、§5 字幕合併策略
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from src.lib.errors import FFmpegError, FileAccessError

if TYPE_CHECKING:
    from src.models.recording import RecordingConfig


def _get_ffmpeg_path() -> str:
    """取得 FFmpeg 執行檔路徑"""
    return os.environ.get("RECORD_AI_FFMPEG_PATH", "ffmpeg")


def _run_ffmpeg(args: list[str], description: str) -> subprocess.CompletedProcess[str]:
    """
    執行 FFmpeg 命令

    Args:
        args: FFmpeg 命令參數列表
        description: 操作描述（用於錯誤訊息）

    Returns:
        完成的子程序結果

    Raises:
        FFmpegError: FFmpeg 執行失敗時
    """
    ffmpeg_path = _get_ffmpeg_path()
    cmd = [ffmpeg_path, *args]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise FFmpegError(
                f"{description}失敗: FFmpeg 返回代碼 {result.returncode}\n"
                f"stderr: {result.stderr}"
            )
        return result
    except FileNotFoundError:
        raise FFmpegError(
            f"找不到 FFmpeg 執行檔: {ffmpeg_path}\n"
            "請安裝 FFmpeg 或設定 RECORD_AI_FFMPEG_PATH 環境變數"
        )
    except subprocess.SubprocessError as e:
        raise FFmpegError(f"{description}失敗: {e}")


def record_screen(config: RecordingConfig) -> Path:
    """
    錄製螢幕

    使用 FFmpeg x11grab 進行螢幕錄製。

    Args:
        config: 錄製配置

    Returns:
        輸出影片檔案路徑

    Raises:
        FFmpegError: FFmpeg 執行失敗時
        FileAccessError: 輸出路徑無法寫入時
    """
    output_path = config.output_path

    # 驗證輸出目錄可寫入
    output_dir = output_path.parent
    if not output_dir.exists():
        raise FileAccessError(f"輸出目錄不存在: {output_dir}")
    if not os.access(output_dir, os.W_OK):
        raise FileAccessError(f"輸出目錄無寫入權限: {output_dir}")

    # 建構 FFmpeg 命令
    args = [
        "-y",  # 覆寫輸出檔案
        "-f", "x11grab",
        "-video_size", f"{config.width}x{config.height}",
        "-framerate", str(config.fps),
        "-i", config.display,
    ]

    # 加入音訊錄製（如果啟用）
    if config.audio_enabled:
        args.extend([
            "-f", "pulse",
            "-i", "default",
        ])

    # 視訊編碼設定
    args.extend([
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "23",
    ])

    # 音訊編碼設定（如果啟用）
    if config.audio_enabled:
        args.extend([
            "-c:a", "aac",
            "-b:a", "128k",
        ])

    # 最大錄製時間
    args.extend([
        "-t", str(config.max_duration),
    ])

    # 輸出檔案
    args.append(str(output_path))

    _run_ffmpeg(args, "螢幕錄製")
    return output_path


def extract_audio(
    video_path: Path,
    output_path: Path | None = None,
    *,
    whisper_compatible: bool = False,
) -> Path:
    """
    從影片提取音訊

    Args:
        video_path: 輸入影片路徑
        output_path: 輸出音訊路徑（預設為影片路徑加上 .wav 副檔名）
        whisper_compatible: 是否輸出 Whisper 相容格式（16kHz 單聲道 WAV）

    Returns:
        輸出音訊檔案路徑

    Raises:
        FFmpegError: FFmpeg 執行失敗時
        FileAccessError: 輸入檔案不存在時
    """
    if not video_path.exists():
        raise FileAccessError(f"影片檔案不存在: {video_path}")

    if output_path is None:
        output_path = video_path.with_suffix(".wav")

    args = [
        "-y",
        "-i", str(video_path),
        "-vn",  # 不要視訊
    ]

    if whisper_compatible:
        # Whisper 需要 16kHz 單聲道 WAV 格式
        args.extend([
            "-ar", "16000",  # 16kHz 取樣率
            "-ac", "1",      # 單聲道
            "-c:a", "pcm_s16le",  # 16-bit PCM
        ])
    else:
        args.extend([
            "-c:a", "pcm_s16le",
        ])

    args.append(str(output_path))

    _run_ffmpeg(args, "音訊提取")
    return output_path


def merge_soft_subtitle(video: Path, subtitle: Path, output: Path) -> Path:
    """
    軟字幕合併（外部字幕軌道）

    將字幕作為獨立軌道嵌入影片，播放器可選擇開關。

    Args:
        video: 輸入影片路徑
        subtitle: 輸入字幕路徑
        output: 輸出影片路徑

    Returns:
        輸出影片路徑

    Raises:
        FFmpegError: FFmpeg 執行失敗時
        FileAccessError: 輸入檔案不存在時
    """
    if not video.exists():
        raise FileAccessError(f"影片檔案不存在: {video}")
    if not subtitle.exists():
        raise FileAccessError(f"字幕檔案不存在: {subtitle}")

    args = [
        "-y",
        "-i", str(video),
        "-i", str(subtitle),
        "-c", "copy",
        "-c:s", "mov_text",
        str(output),
    ]

    _run_ffmpeg(args, "軟字幕合併")
    return output


def merge_hard_subtitle(video: Path, subtitle: Path, output: Path) -> Path:
    """
    硬字幕合併（燒入影片）

    將字幕直接渲染到影片畫面中，無法關閉。

    Args:
        video: 輸入影片路徑
        subtitle: 輸入字幕路徑（支援 SRT 和 ASS 格式）
        output: 輸出影片路徑

    Returns:
        輸出影片路徑

    Raises:
        FFmpegError: FFmpeg 執行失敗時
        FileAccessError: 輸入檔案不存在時
    """
    if not video.exists():
        raise FileAccessError(f"影片檔案不存在: {video}")
    if not subtitle.exists():
        raise FileAccessError(f"字幕檔案不存在: {subtitle}")

    # 根據字幕格式選擇濾鏡
    subtitle_ext = subtitle.suffix.lower()
    # 需要轉義路徑中的特殊字元（用於 FFmpeg 濾鏡語法）
    escaped_subtitle_path = str(subtitle).replace("\\", "\\\\").replace(":", "\\:")

    if subtitle_ext == ".ass":
        vf = f"ass={escaped_subtitle_path}"
    else:
        # 預設使用 subtitles 濾鏡（支援 SRT 等格式）
        vf = f"subtitles={escaped_subtitle_path}"

    args = [
        "-y",
        "-i", str(video),
        "-vf", vf,
        "-c:a", "copy",
        str(output),
    ]

    _run_ffmpeg(args, "硬字幕合併")
    return output
