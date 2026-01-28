"""
CLI 命令定義

參考：contracts/cli-contract.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import click

from src.cli.validators import (
    validate_display,
    validate_duration,
    validate_fps,
    validate_input_file,
    validate_output_path,
    validate_resolution,
)
from src.lib.errors import ExitCode, RecordAIError


# 全域選項
pass_context = click.make_pass_decorator(dict, ensure=True)


@click.group()
@click.version_option(version="0.1.0", prog_name="record-ai")
@click.option("--verbose", "-v", is_flag=True, help="詳細輸出")
@click.option("--quiet", "-q", is_flag=True, help="靜默模式（僅輸出錯誤）")
@click.pass_context
def cli(ctx: click.Context, verbose: bool, quiet: bool) -> None:
    """AI 輔助螢幕錄製與字幕系統"""
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    ctx.obj["quiet"] = quiet


@cli.command()
@click.option("--screen", default=":0.0", help="X11 顯示器標識符")
@click.option("--fps", default=24, type=int, help="幀率 (1-60)")
@click.option("--resolution", default="1280x720", help="解析度 (WIDTHxHEIGHT)")
@click.option("--audio/--no-audio", default=False, help="是否錄製音訊")
@click.option("--duration", default=1800, type=int, help="最大錄製秒數 (1-1800)")
@click.option("-o", "--output", required=True, help="輸出 MP4 檔案路徑")
@click.pass_context
def record(
    ctx: click.Context,
    screen: str,
    fps: int,
    resolution: str,
    audio: bool,
    duration: int,
    output: str,
) -> None:
    """錄製螢幕"""
    verbose = ctx.obj.get("verbose", False)
    quiet = ctx.obj.get("quiet", False)

    try:
        # 驗證參數
        display = validate_display(screen)
        fps = validate_fps(fps)
        width, height = validate_resolution(resolution)
        duration = validate_duration(duration)
        output_path = validate_output_path(output, extension=".mp4")

        # 建立錄製配置
        from src.models.recording import RecordingConfig
        from src.services.recorder import ScreenRecorder

        config = RecordingConfig(
            display=display,
            fps=fps,
            width=width,
            height=height,
            audio_enabled=audio,
            max_duration=duration,
            output_path=output_path,
        )

        if not quiet:
            click.echo(f"開始錄製... (最大 {duration} 秒，按 Ctrl+C 停止)")
            if verbose:
                click.echo(f"  顯示器: {display}")
                click.echo(f"  解析度: {width}x{height}")
                click.echo(f"  幀率: {fps}")
                click.echo(f"  音訊: {'是' if audio else '否'}")

        # 執行錄製
        recorder = ScreenRecorder()
        recorder.start_recording(config)
        recording = recorder.wait_for_recording()

        # 輸出結果
        if recorder.was_interrupted:
            if not quiet:
                click.echo(f"錄製已停止（使用者中斷）")
        elif recording.duration >= duration:
            if not quiet:
                click.echo(f"Recording stopped: maximum duration ({duration}s) reached")

        click.echo(f"Recording saved to: {output_path}")

    except RecordAIError as e:
        click.echo(f"錯誤: {e}", err=True)
        sys.exit(e.exit_code)
    except KeyboardInterrupt:
        click.echo("錄製已取消", err=True)
        sys.exit(ExitCode.USER_INTERRUPT)


@cli.command()
@click.option(
    "--mode",
    type=click.Choice(["flow", "speech"]),
    required=True,
    help="字幕模式: flow 或 speech",
)
@click.option("--video", required=True, help="輸入影片路徑")
@click.option("--steps", help="步驟檔案路徑（flow 模式必填）")
@click.option(
    "--format",
    "subtitle_format",
    type=click.Choice(["srt", "ass"]),
    default="srt",
    help="輸出格式",
)
@click.option("--language", help="語言代碼（speech 模式，auto 表示自動偵測）")
@click.option("--model", default="base", help="Whisper 模型（speech 模式）")
@click.option("-o", "--output", required=True, help="輸出字幕檔案路徑")
@click.pass_context
def subtitle(
    ctx: click.Context,
    mode: str,
    video: str,
    steps: str | None,
    subtitle_format: str,
    language: str | None,
    model: str,
    output: str,
) -> None:
    """生成字幕"""
    verbose = ctx.obj.get("verbose", False)
    quiet = ctx.obj.get("quiet", False)

    try:
        # 驗證影片檔案
        video_path = validate_input_file(video, extensions=[".mp4", ".avi", ".mkv", ".webm"])

        # 驗證輸出路徑
        ext = ".ass" if subtitle_format == "ass" else ".srt"
        output_path = validate_output_path(output, extension=ext)

        from src.models.subtitle import SubtitleFormat
        from src.services.formatter import save_subtitle

        fmt = SubtitleFormat.ASS if subtitle_format == "ass" else SubtitleFormat.SRT

        if mode == "flow":
            # Flow 模式：從 steps file 生成
            if not steps:
                raise click.UsageError("flow 模式需要 --steps 參數")

            steps_path = validate_input_file(steps, extensions=[".json"])

            from src.services.subtitle_flow import generate_from_steps_file

            if not quiet:
                click.echo(f"從 steps file 生成字幕: {steps_path}")

            track = generate_from_steps_file(steps_path, fmt)
            save_subtitle(track, output_path, fmt)

            click.echo(f"Subtitles saved to: {output_path}")

        else:
            # Speech 模式：從影片音訊生成
            from src.services.subtitle_stt import generate_from_audio

            if not quiet:
                click.echo(f"從影片音訊生成字幕: {video_path}")
                if verbose:
                    click.echo(f"  模型: {model}")
                    click.echo(f"  語言: {language or 'auto'}")

            track, detected_language = generate_from_audio(
                video_path=video_path,
                model_name=model,
                language=language,
                subtitle_format=fmt,
            )
            save_subtitle(track, output_path, fmt)

            if detected_language:
                click.echo(f"Subtitles saved to: {output_path} (detected language: {detected_language})")
            else:
                click.echo(f"Subtitles saved to: {output_path}")

    except RecordAIError as e:
        click.echo(f"錯誤: {e}", err=True)
        sys.exit(e.exit_code)
    except click.UsageError:
        raise
    except Exception as e:
        click.echo(f"錯誤: {e}", err=True)
        sys.exit(ExitCode.GENERAL_ERROR)


@cli.command()
@click.option("--video", required=True, help="輸入影片路徑")
@click.option("--subtitle", "subtitle_path", required=True, help="輸入字幕路徑")
@click.option(
    "--mode",
    "merge_mode",
    type=click.Choice(["soft", "hard"]),
    default="soft",
    help="合併模式",
)
@click.option("-o", "--output", required=True, help="輸出影片路徑")
@click.pass_context
def merge(
    ctx: click.Context,
    video: str,
    subtitle_path: str,
    merge_mode: str,
    output: str,
) -> None:
    """合併字幕與影片"""
    verbose = ctx.obj.get("verbose", False)
    quiet = ctx.obj.get("quiet", False)

    try:
        # 驗證輸入檔案
        video_path = validate_input_file(video, extensions=[".mp4", ".avi", ".mkv", ".webm"])
        sub_path = validate_input_file(subtitle_path, extensions=[".srt", ".ass"])
        output_path = validate_output_path(output, extension=".mp4")

        from src.services.merger import merge_subtitles
        from src.models.processing import ProcessingJob
        from src.models.subtitle import MergeMode

        mode_enum = MergeMode.HARD if merge_mode == "hard" else MergeMode.SOFT

        job = ProcessingJob(
            video_path=video_path,
            subtitle_path=sub_path,
            output_path=output_path,
            merge_mode=mode_enum,
        )

        if not quiet:
            click.echo(f"合併字幕... ({'硬字幕' if merge_mode == 'hard' else '軟字幕'})")
            if verbose:
                click.echo(f"  影片: {video_path}")
                click.echo(f"  字幕: {sub_path}")
                click.echo(f"  輸出: {output_path}")

        merge_subtitles(job)

        click.echo(f"Merged video saved to: {output_path}")

    except RecordAIError as e:
        click.echo(f"錯誤: {e}", err=True)
        sys.exit(e.exit_code)
    except Exception as e:
        click.echo(f"錯誤: {e}", err=True)
        sys.exit(ExitCode.GENERAL_ERROR)


@cli.command()
@click.option("--screen", default=":0.0", help="X11 顯示器標識符")
@click.option("--fps", default=24, type=int, help="幀率 (1-60)")
@click.option("--resolution", default="1280x720", help="解析度 (WIDTHxHEIGHT)")
@click.option("--audio/--no-audio", default=False, help="是否錄製音訊")
@click.option("--duration", default=1800, type=int, help="最大錄製秒數 (1-1800)")
@click.option(
    "--subtitle-mode",
    type=click.Choice(["flow", "speech"]),
    required=True,
    help="字幕模式",
)
@click.option("--steps", help="步驟檔案路徑（flow 模式必填）")
@click.option(
    "--subtitle-format",
    type=click.Choice(["srt", "ass"]),
    default="srt",
    help="字幕格式",
)
@click.option("--language", help="語言代碼（speech 模式）")
@click.option("--model", default="base", help="Whisper 模型（speech 模式）")
@click.option(
    "--merge-mode",
    type=click.Choice(["soft", "hard"]),
    default="soft",
    help="合併模式",
)
@click.option("--keep-intermediate", is_flag=True, help="保留中間檔案")
@click.option("-o", "--output", required=True, help="輸出影片路徑")
@click.pass_context
def run(
    ctx: click.Context,
    screen: str,
    fps: int,
    resolution: str,
    audio: bool,
    duration: int,
    subtitle_mode: str,
    steps: str | None,
    subtitle_format: str,
    language: str | None,
    model: str,
    merge_mode: str,
    keep_intermediate: bool,
    output: str,
) -> None:
    """一站式命令：錄製 + 字幕 + 合併"""
    verbose = ctx.obj.get("verbose", False)
    quiet = ctx.obj.get("quiet", False)

    # 暫存檔案路徑
    temp_video: Path | None = None
    temp_subtitle: Path | None = None

    try:
        # 驗證參數
        display = validate_display(screen)
        fps = validate_fps(fps)
        width, height = validate_resolution(resolution)
        duration = validate_duration(duration)
        output_path = validate_output_path(output, extension=".mp4")

        if subtitle_mode == "flow" and not steps:
            raise click.UsageError("flow 模式需要 --steps 參數")

        # 設定暫存路徑
        temp_video = output_path.with_suffix(".raw.mp4")
        sub_ext = ".ass" if subtitle_format == "ass" else ".srt"
        temp_subtitle = output_path.with_suffix(sub_ext)

        # 1. 錄製
        from src.models.recording import RecordingConfig
        from src.services.recorder import ScreenRecorder

        config = RecordingConfig(
            display=display,
            fps=fps,
            width=width,
            height=height,
            audio_enabled=audio,
            max_duration=duration,
            output_path=temp_video,
        )

        if not quiet:
            click.echo(f"[1/3] 開始錄製... (最大 {duration} 秒，按 Ctrl+C 停止)")

        recorder = ScreenRecorder()
        recorder.start_recording(config)
        recording = recorder.wait_for_recording()

        if not quiet:
            if recorder.was_interrupted:
                click.echo(f"      錄製已停止（使用者中斷）")
            click.echo(f"      錄製完成: {temp_video}")

        # 2. 生成字幕
        from src.models.subtitle import SubtitleFormat, MergeMode
        from src.services.formatter import save_subtitle

        fmt = SubtitleFormat.ASS if subtitle_format == "ass" else SubtitleFormat.SRT

        if not quiet:
            click.echo(f"[2/3] 生成字幕...")

        if subtitle_mode == "flow":
            steps_path = validate_input_file(steps, extensions=[".json"])  # type: ignore
            from src.services.subtitle_flow import generate_from_steps_file
            track = generate_from_steps_file(steps_path, fmt)
        else:
            from src.services.subtitle_stt import generate_from_audio
            track, _ = generate_from_audio(
                video_path=temp_video,
                model_name=model,
                language=language,
                subtitle_format=fmt,
            )

        save_subtitle(track, temp_subtitle, fmt)

        if not quiet:
            click.echo(f"      字幕完成: {temp_subtitle}")

        # 3. 合併
        from src.services.merger import merge_subtitles
        from src.models.processing import ProcessingJob

        mode_enum = MergeMode.HARD if merge_mode == "hard" else MergeMode.SOFT

        job = ProcessingJob(
            video_path=temp_video,
            subtitle_path=temp_subtitle,
            output_path=output_path,
            merge_mode=mode_enum,
        )

        if not quiet:
            click.echo(f"[3/3] 合併字幕...")

        merge_subtitles(job)

        if not quiet:
            click.echo(f"      合併完成: {output_path}")

        # 清理暫存檔案
        if not keep_intermediate:
            if temp_video.exists():
                temp_video.unlink()
            if temp_subtitle.exists():
                temp_subtitle.unlink()
        else:
            if not quiet:
                click.echo(f"      保留中間檔案:")
                click.echo(f"        - {temp_video}")
                click.echo(f"        - {temp_subtitle}")

        click.echo(f"完成! 輸出: {output_path}")

    except RecordAIError as e:
        click.echo(f"錯誤: {e}", err=True)
        sys.exit(e.exit_code)
    except click.UsageError:
        raise
    except KeyboardInterrupt:
        click.echo("操作已取消", err=True)
        # 清理可能已建立的暫存檔案
        if temp_video and temp_video.exists():
            temp_video.unlink()
        if temp_subtitle and temp_subtitle.exists():
            temp_subtitle.unlink()
        sys.exit(ExitCode.USER_INTERRUPT)
    except Exception as e:
        click.echo(f"錯誤: {e}", err=True)
        sys.exit(ExitCode.GENERAL_ERROR)
