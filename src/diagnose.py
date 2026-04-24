import os
import sys
import time
from pathlib import Path
import subprocess
import threading

# プロジェクトルートを path に追加
sys.path.append(str(Path(__file__).resolve().parent.parent))

try:
    from src import config
    from anthropic import Anthropic
    import sounddevice as sd
    import numpy as np
    import pyperclip
    import pyautogui
    from pynput import keyboard
except ImportError as e:
    print(f"❌ ライブラリのインポートに失敗しました: {e}")
    sys.exit(1)

def check_api_key():
    print("\n🔍 [1/5] Claude API キーのチェック中...")
    key = config.ANTHROPIC_API_KEY
    if not key:
        print("   ❌ ANTHROPIC_API_KEY が設定されていません。")
        return False
    try:
        client = Anthropic(api_key=key)
        client.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=8,
            messages=[{"role": "user", "content": "ping"}],
        )
        print("   ✅ API キーは有効です。")
        return True
    except Exception as e:
        print(f"   ❌ API キーが無効か、通信エラーが発生しました: {e}")
        return False

def check_microphone():
    print("\n🔍 [2/5] マイク入力のチェック中 (2秒間録音します)...")
    try:
        duration = 2.0
        fs = config.SAMPLE_RATE
        recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
        sd.wait()
        volume_norm = np.linalg.norm(recording) / len(recording)
        if volume_norm < 0.001:
            print(f"   ⚠️  録音されましたが、音が非常に小さいようです (Norm: {volume_norm:.6f})。")
        else:
            print(f"   ✅ マイク入力が確認されました (Norm: {volume_norm:.6f})。")
        return True
    except Exception as e:
        print(f"   ❌ マイクの録音に失敗しました: {e}")
        return False

def check_clipboard_and_paste():
    print("\n🔍 [3/5] クリップボードとペーストのチェック中...")
    test_text = "Aqua Diagnostic Text"
    try:
        pyperclip.copy(test_text)
        time.sleep(0.1)
        if pyperclip.paste() == test_text:
            print("   ✅ クリップボードの読取/書込は正常です。")
            print("   ⚠️  今から3秒後に、この画面に直接テキストを「貼り付け」します。")
            print("      カーソルを動かさずにお待ちください...")
            time.sleep(3)
            if sys.platform == "darwin":
                script = 'tell application "System Events" to keystroke "v" using command down'
                subprocess.run(["osascript", "-e", script], check=False)
            else:
                pyautogui.hotkey("ctrl", "v")
            print("\n   👉 上の行に 'Aqua Diagnostic Text' と表示されましたか？")
        else:
            print("   ❌ クリップボードの同期に失敗しました。")
        return True
    except Exception as e:
        print(f"   ❌ クリップボード操作エラー: {e}")
        return False

def check_hotkey_detection():
    print("\n🔍 [4/5] ホットキー検知（入力監視）のテスト中...")
    print("   ⚠️  今から5秒間のうちに、キーボードの 'Option' と 'Space' を同時に押してください。")
    
    detected = {"alt": False, "both": False}
    
    def on_press(key):
        if key in (keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r):
            detected["alt"] = True
        if key == keyboard.Key.space and detected["alt"]:
            detected["both"] = True
            print("      ✅ Option + Space を検知しました！")
            return False # Stop listener

    with keyboard.Listener(on_press=on_press) as listener:
        timer = threading.Timer(5.0, listener.stop)
        timer.start()
        listener.join()
        timer.cancel()

    if detected["both"]:
        print("   ✅ ホットキーの検知は正常です。")
        return True
    else:
        print("   ❌ ホットキーを検知できませんでした。")
        print("      「システム設定 > プライバシーとセキュリティ > 入力監視」で")
        print("      使用しているターミナル（Terminal.app等）が許可されているか確認してください。")
        return False

def check_accessibility():
    print("\n🔍 [5/5] macOS アクセシビリティ権限のチェック中...")
    if sys.platform != "darwin":
        return True
    print("   ⚠️  今から Shift キーを1回シミュレートします...")
    try:
        pyautogui.press('shift')
        print("   ✅ コマンドは送信されました。")
    except Exception as e:
        print(f"   ❌ 実行エラー: {e}")
    return True

if __name__ == "__main__":
    print("=== Aqua Voice Clone 究極診断システム ===\n")
    results = [
        check_api_key(),
        check_microphone(),
        check_clipboard_and_paste(),
        check_hotkey_detection(),
        check_accessibility()
    ]
    
    print("\n--- 診断結果まとめ ---")
    if all(results):
        print("✨ すべての主要チェックを通過しました。")
        print("💡 もし動かない場合は、アプリを再起動し、Option + Space を一秒程度長押ししてみてください。")
    else:
        print("🚨 いくつかの項目で問題が見つかりました。")
