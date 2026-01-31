"""
PyInstaller 打包腳本

將應用程式打包為可攜式資料夾。
參考：research.md §2 Packaging Strategy
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = PROJECT_ROOT / "build" / "dist"
APP_NAME = "record-ai"


def get_pyinstaller_args() -> list[str]:
    """取得 PyInstaller 命令行參數"""
    entry_point = str(PROJECT_ROOT / "src" / "gui" / "__init__.py")

    args = [
        "pyinstaller",
        "--name", APP_NAME,
        "--noconfirm",
        "--clean",
        # 資料夾模式（非單一檔案）
        "--onedir",
        # 隱藏 console
        "--windowed",
        # 排除未使用模組 (T046: 最佳化)
        "--exclude-module", "tkinter",
        "--exclude-module", "test",
        "--exclude-module", "unittest",
        "--exclude-module", "pip",
        "--exclude-module", "setuptools",
        "--exclude-module", "wheel",
        "--exclude-module", "pkg_resources",
        "--exclude-module", "numpy.testing",
        "--exclude-module", "scipy",
        "--exclude-module", "matplotlib",
        # 額外匯入
        "--hidden-import", "PySide6.QtMultimedia",
        "--hidden-import", "PySide6.QtMultimediaWidgets",
        # 輸出目錄
        "--distpath", str(DIST_DIR),
        "--workpath", str(PROJECT_ROOT / "build" / "work"),
        "--specpath", str(PROJECT_ROOT / "build"),
    ]

    # T046: UPX 壓縮
    upx_path = shutil.which("upx")
    if upx_path:
        args.extend(["--upx-dir", str(Path(upx_path).parent)])

    # 加入圖示資源
    icons_dir = PROJECT_ROOT / "src" / "gui" / "resources" / "icons"
    if icons_dir.exists():
        args.extend(["--add-data", f"{icons_dir}:resources/icons"])

    args.append(entry_point)
    return args


def create_portable_layout() -> None:
    """建立可攜式資料夾結構"""
    app_dist = DIST_DIR / APP_NAME

    # 建立子目錄
    (app_dist / "config").mkdir(parents=True, exist_ok=True)
    (app_dist / "models").mkdir(parents=True, exist_ok=True)
    (app_dist / "logs").mkdir(parents=True, exist_ok=True)

    # 複製預設設定
    default_config = PROJECT_ROOT / "src" / "config" / "default_settings.json"
    if default_config.exists():
        shutil.copy2(default_config, app_dist / "config" / "settings.json")

    print(f"可攜式資料夾已建立: {app_dist}")


def build() -> None:
    """執行打包"""
    print(f"開始打包 {APP_NAME}...")
    print(f"專案根目錄: {PROJECT_ROOT}")
    print(f"輸出目錄: {DIST_DIR}")

    args = get_pyinstaller_args()
    result = subprocess.run(args, check=False)

    if result.returncode != 0:
        print("PyInstaller 打包失敗", file=sys.stderr)
        sys.exit(1)

    create_portable_layout()
    print("打包完成！")


if __name__ == "__main__":
    build()
