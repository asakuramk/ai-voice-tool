import subprocess
import sys
import os
from pathlib import Path

class RecordingBar:
    """録音中（赤）や処理中（青）の状態を画面下部に表示するインジケータ。"""
    
    def __init__(self):
        self._process = None
        self._script_path = Path(__file__).parent / "bar_gui.py"
        self._current_mode = None

    def start(self, mode="recording"):
        """バーを表示（別プロセスで開始）。mode は 'recording' (赤) または 'processing' (青)"""
        if self._process and self._process.poll() is None and self._current_mode == mode:
            return
        
        self.stop()
        
        color = "red" if mode == "recording" else "blue"
        try:
            # stdin=PIPE を指定して、後から進捗を送れるようにする
            self._process = subprocess.Popen(
                [sys.executable, str(self._script_path), color],
                stdin=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            self._current_mode = mode
            print(f"📋 [Visual Feedback] {mode} バーを表示しました。")
        except Exception as e:
            print(f"⚠️ [Visual Feedback] バーの表示に失敗しました: {e}")

    def update_progress(self, percentage):
        """バーの進捗（0-100）を更新する。"""
        if self._process and self._process.poll() is None:
            try:
                self._process.stdin.write(f"{percentage}\n")
                self._process.stdin.flush()
            except Exception as e:
                print(f"⚠️ [Visual Feedback] 進捗更新に失敗: {e}")

    def stop(self):
        """バーを非表示にする。"""
        if self._process:
            try:
                self._process.terminate()
                self._process.wait(timeout=0.5)
            except:
                try: self._process.kill()
                except: pass
            self._process = None
            self._current_mode = None
            print("📋 [Visual Feedback] バーを消去しました。")
