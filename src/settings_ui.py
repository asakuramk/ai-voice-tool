import webbrowser
import threading
import sys
import os
import time

# プロジェクトルートをインポートパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from src.settings_server import run_server, PORT
except ImportError:
    # 直接実行の場合のパス解決
    from settings_server import run_server, PORT

def main():
    """設定サーバーを起動し、ブラウザを開く。"""
    # サーバーを別スレッドで起動
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # 少し待ってからブラウザを開く
    time.sleep(1.0)
    url = f"http://localhost:{PORT}"
    print(f"\n🌍 ブラウザでホーム画面を開きます: {url}")
    print("   (このブラウザ画面で「開始」を押すと、録音が有効になります)\n")
    
    webbrowser.open(url)
    
    # メインスレッドを維持
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 設定画面を終了します。")

if __name__ == "__main__":
    main()
