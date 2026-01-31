"""
螢幕偵測

偵測可用螢幕/顯示器資訊。
參考：contracts/gui-contract.md §5 ScreenDiscovery
      data-model.md §3 ScreenInfo
"""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtWidgets import QApplication


@dataclass
class ScreenInfo:
    """螢幕資訊"""

    display: str
    name: str
    width: int
    height: int
    x: int
    y: int
    is_primary: bool

    @property
    def resolution(self) -> str:
        return f"{self.width}x{self.height}"

    @property
    def display_label(self) -> str:
        primary = " (主要)" if self.is_primary else ""
        return f"{self.name} - {self.resolution}{primary}"


class ScreenDiscovery:
    """螢幕偵測"""

    @staticmethod
    def get_available_screens() -> list[ScreenInfo]:
        """取得所有可用螢幕"""
        app = QApplication.instance()
        if app is None:
            return []

        screens = app.screens()
        primary = app.primaryScreen()
        result: list[ScreenInfo] = []

        for i, screen in enumerate(screens):
            geo = screen.geometry()
            result.append(ScreenInfo(
                display=f":0.0+{geo.x()},{geo.y()}",
                name=screen.name() or f"螢幕 {i + 1}",
                width=geo.width(),
                height=geo.height(),
                x=geo.x(),
                y=geo.y(),
                is_primary=(screen == primary),
            ))

        return result

    @staticmethod
    def get_primary_screen() -> ScreenInfo | None:
        """取得主螢幕"""
        screens = ScreenDiscovery.get_available_screens()
        for s in screens:
            if s.is_primary:
                return s
        return screens[0] if screens else None
