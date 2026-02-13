from __future__ import annotations
from typing import Callable, Optional
from pynput import keyboard

class HotkeyListener:
    """Option + Space でトグル操作を提供するグローバルホットキーリスナー。"""

    def __init__(self, on_toggle: Callable[[], None]) -> None:
        self._on_toggle = on_toggle
        self._alt_pressed = False
        self._space_pressed = False  # 二重発火防止用フラグ
        self._listener: Optional[keyboard.Listener] = None

    def start(self) -> None:
        """バックグラウンドスレッドでキー監視を開始する。"""
        self._listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release,
        )
        self._listener.daemon = True
        self._listener.start()

    def stop(self) -> None:
        """キー監視を停止する。"""
        if self._listener is not None:
            self._listener.stop()
            self._listener = None

    def join(self) -> None:
        """リスナースレッドの終了を待つ。"""
        if self._listener is not None:
            self._listener.join()

    def _on_press(self, key: Optional[keyboard.Key | keyboard.KeyCode]) -> None:
        """キー押下イベントハンドラ。"""
        if key in (keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r):
            self._alt_pressed = True
            return

        if self._alt_pressed and key == keyboard.Key.space:
            if not self._space_pressed:
                self._space_pressed = True
                self._on_toggle()

    def _on_release(self, key: Optional[keyboard.Key | keyboard.KeyCode]) -> None:
        """キーリリースイベントハンドラ。"""
        if key in (keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r):
            self._alt_pressed = False
        
        if key == keyboard.Key.space:
            self._space_pressed = False
