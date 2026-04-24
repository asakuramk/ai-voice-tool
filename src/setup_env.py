import sys
import subprocess
import importlib.util
import time

REQUIRED_LIBS = [
    ("psutil", "psutil"),
    ("anthropic", "anthropic"),
    ("whisper", "openai-whisper"),
    ("pynput", "pynput"),
    ("sounddevice", "sounddevice"),
    ("scipy", "scipy"),
    ("numpy", "numpy"),
    ("dotenv", "python-dotenv"),
    ("pydub", "pydub"),
    ("AppKit", "pyobjc-framework-Cocoa")
]

def check_and_install():
    print("\n[0%] 起動準備を開始します...")
    total = len(REQUIRED_LIBS)
    
    for i, (import_name, pip_name) in enumerate(REQUIRED_LIBS):
        progress = int((i / total) * 100)
        print(f"[{progress}%] ライブラリを確認中: {pip_name}...")
        
        if importlib.util.find_spec(import_name) is None:
            print(f"[{progress}%] 🛠 {pip_name} をセットアップしています (数秒かかります)...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception as e:
                print(f"❌ {pip_name} のセットアップに失敗しました。インターネット接続を確認してください。")
        
        time.sleep(0.1) # 視認性のための微小な待機

    print("[100%] すべての準備が整いました！\n")

if __name__ == "__main__":
    check_and_install()
