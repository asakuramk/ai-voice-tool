"""
auto_paster.py — クリップボード＋自動ペーストモジュール

清書済みテキストをクリップボードにコピーし、
Cmd+V をシミュレートしてアクティブな入力フィールドにペーストします。

────────────────────────────────────────────────────
⚠️  macOS 権限に関する注意:
   Cmd+V のキー入力シミュレーションには「アクセシビリティ」権限が必要です。
   「システム設定 > プライバシーとセキュリティ > アクセシビリティ」で
   ターミナル（または IDE）を追加・許可してください。

   pyautogui は内部的に macOS の Quartz Event API を使用しており、
   権限が不足している場合は何も起きない（エラーも出ない）ことがあります。
────────────────────────────────────────────────────
"""

import platform
import subprocess
import time

import pyautogui
import pyperclip

from . import config


def _switch_to_english_ime_macos() -> None:
    """macOS で入力を「英数」に切り替える（日本語 IME 対策）。"""
    try:
        subprocess.run(
            ["osascript", "-e", 'tell application "System Events" to key code 102'],
            check=False,
            capture_output=True
        )
        time.sleep(0.05)
    except Exception as e:
        print(f"⚠️  IME 切り替えエラー: {e}")


def _macos_paste_applescript() -> None:
    """AppleScript を使用して Cmd+V をシミュレートする (macOS 向け)。"""
    # 短い待機(delay)を入れることで入力受取を確実にする
    script = 'delay 0.1\ntell application "System Events" to keystroke "v" using command down'
    try:
        subprocess.run(["osascript", "-e", script], check=False)
    except Exception as e:
        print(f"⚠️  AppleScript ペーストエラー: {e}")
        # フォールバック: pyautogui
        pyautogui.hotkey("command", "v")


def type_placeholder() -> None:
    """カーソル位置に処理中のインジケータ（...）を入力する。"""
    if platform.system() == "Darwin":
        _switch_to_english_ime_macos()
        # AppleScript による入力
        script = 'delay 0.05\ntell application "System Events" to keystroke "..."'
        subprocess.run(["osascript", "-e", script], check=False)
    else:
        pyautogui.write("...")
    print("📋 [Progress] 処理を開始しました...")


def remove_placeholder() -> None:
    """プレースホルダー (...) を削除する。"""
    # 3文字分バックスペースを送信
    if platform.system() == "Darwin":
        script = 'tell application "System Events" to key code 51 repeat 3' # 51 is Backspace
        subprocess.run(["osascript", "-e", script], check=False)
    else:
        for _ in range(3):
            pyautogui.press("backspace")
    print("📋 プレースホルダー (...) を削除しました。")


def play_completion_sound() -> None:
    """完了を知らせるシステム音を鳴らす。"""
    if platform.system() == "Darwin":
        try:
            # macOS 標準の Ping 音を再生
            subprocess.run(["afplay", "/System/Library/Sounds/Ping.aiff"], check=False)
        except Exception:
            pass


def paste_text(text: str) -> None:
    """テキストをクリップボードにコピーし、同期を確認してから確実に貼り付ける。"""
    if not text:
        return

    # 1. クリップボードにコピー
    pyperclip.copy(text)
    
    # 2. クリップボードへの反映を数回確認 (同期の保証)
    success = False
    for i in range(10):
        if pyperclip.paste() == text:
            success = True
            break
        time.sleep(0.05)
    
    if not success:
        print("⚠️ [System] クリップボードの同期に失敗しましたが、継続を試みます...")
        time.sleep(0.1)

    if platform.system() == "Darwin":
        # macOS: AppleScript で確実に貼り付け
        _macos_paste_applescript()
    else:
        # Windows/Linux: pyautogui
        pyautogui.hotkey("ctrl", "v")
    
    print(f"📋 [System] ペーストを実行しました ({len(text)} 文字)")
    
    # 4. 完了音を鳴らす
    play_completion_sound()
