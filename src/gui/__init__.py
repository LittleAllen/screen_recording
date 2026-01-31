"""
GUI 模組

提供圖形使用者介面，支援螢幕錄製、字幕生成、預覽與匯出。
"""

from __future__ import annotations

import logging
import os
import shutil
import sys
from pathlib import Path


def _get_app_dir() -> Path:
    """取得應用程式根目錄（可攜式路徑）"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent.parent


def _validate_startup(app_dir: Path) -> list[str]:
    """
    啟動驗證：檢查必要相依

    Returns:
        缺少的相依項目列表（空表示全部通過）
    """
    errors: list[str] = []

    if not shutil.which("ffmpeg") and not (app_dir / "ffmpeg").exists():
        ffmpeg_env = os.environ.get("RECORD_AI_FFMPEG_PATH")
        if not ffmpeg_env or not Path(ffmpeg_env).exists():
            errors.append("找不到 FFmpeg。請確認 FFmpeg 已安裝或放置於應用程式目錄中。")

    return errors


def _setup_logging(app_dir: Path) -> None:
    """設定應用程式日誌"""
    log_dir = app_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "app.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def main() -> None:
    """GUI 應用程式入口點"""
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    app.setApplicationName("Record AI")
    app.setOrganizationName("RecordAI")

    app_dir = _get_app_dir()
    config_dir = app_dir / "config"

    _setup_logging(app_dir)
    logger = logging.getLogger("record_ai.gui")
    logger.info("應用程式啟動")

    startup_errors = _validate_startup(app_dir)

    from src.gui.main_window import MainWindow

    window = MainWindow(config_dir=config_dir, app_dir=app_dir)

    if startup_errors:
        from src.gui.dialogs.error_dialog import show_error_dialog
        show_error_dialog(
            parent=window,
            title="啟動錯誤",
            message="應用程式啟動時發現以下問題：\n\n" + "\n".join(f"• {e}" for e in startup_errors),
        )

    window.show()
    sys.exit(app.exec())
