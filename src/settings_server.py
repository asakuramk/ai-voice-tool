import http.server
import socketserver
import json
import urllib.parse
from pathlib import Path
import sys
import os
import time

from anthropic import Anthropic

# プロジェクトルートをインポートパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import config

PORT = 8081

class SettingsHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        # ... (既存の GET 処理)
        if self.path == "/" or self.path == "/index.html":
            self._serve_file("src/settings_ui.html", "text/html")
        elif self.path == "/api/prompts":
            self._get_prompts()
        elif self.path == "/api/settings":
            self._get_settings()
        elif self.path == "/api/dictionary":
            self._get_dictionary()
        else:
            self.send_error(404)

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode('utf-8'))

        if self.path == "/api/save_prompt":
            self._save_prompt(data)
        elif self.path == "/api/set_active":
            self._set_active(data)
        elif self.path == "/api/save_dict":
            self._save_dict(data)
        elif self.path == "/api/new_prompt":
            self._new_prompt(data)
        elif self.path == "/api/delete_prompt":
            self._delete_prompt(data)
        elif self.path == "/api/generate_prompt":
            self._generate_prompt(data)
        elif self.path == "/api/rename_prompt":
            self._rename_prompt(data)
        elif self.path == "/api/app/start":
            self._start_app()
        elif self.path == "/api/app/stop":
            self._stop_app()
        elif self.path == "/api/app/status":
            self._get_app_status()
        else:
            self.send_error(404)

    # ─── アプリ制御 API ──────────────────────────────────────

    def _get_app_status(self):
        """アプリが実行中かどうかを確認する。"""
        import psutil
        is_running = False
        pid_file = config.PID_FILE
        if pid_file.exists():
            try:
                pid = int(pid_file.read_text().strip())
                if psutil.pid_exists(pid):
                    proc = psutil.Process(pid)
                    if proc.is_running() and "python" in proc.name().lower():
                        is_running = True
            except:
                pass
        self._send_json({"running": is_running})

    def _start_app(self):
        """src.main をバックグラウンドで開始する。"""
        import subprocess
        try:
            # 既に動いていないか再確認
            status = json.loads(self._capture_status())
            if status.get("running"):
                self._send_json({"status": "already_running"})
                return

            # バックグラウンドプロセスとして起動
            # stdout/stderr を無視して完全に切り離す
            cmd = [sys.executable, "-m", "src.main"]
            subprocess.Popen(
                cmd,
                cwd=str(config.PROJECT_ROOT),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
            # 起動に少し時間がかかるため待つ
            time.sleep(1.5)
            self._send_json({"status": "ok"})
        except Exception as e:
            self._send_json({"status": "error", "message": str(e)})

    def _stop_app(self):
        """実行中のアプリを停止する。"""
        from src.process_manager import kill_existing_instance
        try:
            kill_existing_instance()
            self._send_json({"status": "ok"})
        except Exception as e:
            self._send_json({"status": "error", "message": str(e)})

    def _capture_status(self):
        """内部的に状態を取得するヘルパー。"""
        import psutil
        pid_file = config.PID_FILE
        is_running = False
        if pid_file.exists():
            try:
                pid = int(pid_file.read_text().strip())
                if psutil.pid_exists(pid): is_running = True
            except: pass
        return json.dumps({"running": is_running})

    # ─── API 実装 ──────────────────────────────────────────

    def _generate_prompt(self, data):
        user_request = data.get("request")
        if not user_request:
            self.send_error(400)
            return

        try:
            client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
            meta_prompt = """あなたは世界最高峰のプロンプトエンジニアです。
ユーザーの要望に基づき、音声文字起こしテキストを清書・加工するための「システムプロンプト」を作成してください。

## 作成するプロンプトの要件:
- **役割の定義**: AIがどのような専門家として振る舞うべきか。
- **入力の扱い**: 音声認識特有の誤変換やフィラー（えー、あのー）を読み飛ばし、意図を汲み取ること。
- **出力形式**: 具体的なフォーマット（SOAP、箇条書き、報告書形式など）を指定すること。
- **トーン＆マナー**: 「である調」や「ですます調」の指定、専門用語の活用。
- **禁止事項**: 捏造の禁止など。
- **例示**: 1〜2個の短い入出力例を含めること。

ユーザーの要望: {request}

出力は、そのまま prompt.txt として使用可能なシステムプロンプトの内容のみにしてください。前置きや解説は一切不要です。"""

            response = client.messages.create(
                model=config.CLAUDE_MODEL,
                system="You are a prompt engineering expert.",
                messages=[{"role": "user", "content": meta_prompt.format(request=user_request)}],
                max_tokens=1800,
                temperature=0.7,
            )
            text_blocks = [block.text for block in response.content if getattr(block, "type", "") == "text"]
            generated_content = "".join(text_blocks).strip()
            self._send_json({"status": "ok", "prompt": generated_content})
        except Exception as e:
            self._send_json({"status": "error", "message": str(e)})

    def _serve_file(self, rel_path, content_type):
        path = config.PROJECT_ROOT / rel_path
        if path.exists():
            self.send_response(200)
            self.send_header("Content-type", content_type)
            self.end_headers()
            self.wfile.write(path.read_bytes())
        else:
            self.send_error(404)

    def _get_prompts(self):
        files = sorted(list(config.PROMPTS_DIR.glob("*.txt")))
        prompts = []
        for f in files:
            prompts.append({
                "name": f.name,
                "content": f.read_text(encoding="utf-8")
            })
        self._send_json(prompts)

    def _get_settings(self):
        settings = {"active_prompt": "SOAP_Medical.txt"}
        if config.SETTINGS_FILE.exists():
            try:
                with open(config.SETTINGS_FILE, "r", encoding="utf-8") as f:
                    settings = json.load(f)
            except: pass
        self._send_json(settings)

    def _get_dictionary(self):
        dict_file = config.PROJECT_ROOT / "dictionary.json"
        data = {}
        if dict_file.exists():
            try:
                with open(dict_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except: pass
        self._send_json(data)

    def _save_prompt(self, data):
        name = data.get("name")
        content = data.get("content")
        if name and content is not None:
            path = config.PROMPTS_DIR / name
            path.write_text(content, encoding="utf-8")
            self._send_json({"status": "ok"})
        else:
            self.send_error(400)

    def _set_active(self, data):
        name = data.get("name")
        if name:
            settings = {"active_prompt": name}
            with open(config.SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(settings, f, indent=2)
            self._send_json({"status": "ok"})
        else:
            self.send_error(400)

    def _save_dict(self, data):
        dict_file = config.PROJECT_ROOT / "dictionary.json"
        with open(dict_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        self._send_json({"status": "ok"})

    def _new_prompt(self, data):
        name = data.get("name")
        if name:
            if not name.endswith(".txt"): name += ".txt"
            path = config.PROMPTS_DIR / name
            if not path.exists():
                path.write_text("ここに AI への指示を入力してください。", encoding="utf-8")
                self._send_json({"status": "ok"})
            else:
                self._send_json({"status": "error", "message": "既に存在します"})
        else:
            self.send_error(400)

    def _delete_prompt(self, data):
        name = data.get("name")
        if name:
            path = config.PROMPTS_DIR / name
            if path.exists():
                path.unlink()
                self._send_json({"status": "ok"})
            else:
                self.send_error(404)
        else:
            self.send_error(400)

    def _rename_prompt(self, data):
        old_name = data.get("old_name")
        new_name = data.get("new_name")
        if not old_name or not new_name:
            self.send_error(400)
            return
        
        if not new_name.endswith(".txt"): new_name += ".txt"
        
        old_path = config.PROMPTS_DIR / old_name
        new_path = config.PROMPTS_DIR / new_name
        
        if not old_path.exists():
            self._send_json({"status": "error", "message": "元のファイルが見つかりません"})
            return
        
        if new_path.exists():
            self._send_json({"status": "error", "message": "新しい名前は既に存在します"})
            return
            
        try:
            old_path.rename(new_path)
            
            # settings.json の更新（アクティブなプロンプトの名前が変わった場合）
            if config.SETTINGS_FILE.exists():
                with open(config.SETTINGS_FILE, "r+", encoding="utf-8") as f:
                    settings = json.load(f)
                    if settings.get("active_prompt") == old_name:
                        settings["active_prompt"] = new_name
                        f.seek(0)
                        json.dump(settings, f, indent=2)
                        f.truncate()
            
            self._send_json({"status": "ok"})
        except Exception as e:
            self._send_json({"status": "error", "message": str(e)})

    def _send_json(self, data):
        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def log_message(self, format, *args):
        # ログを非表示にする（コンソールを汚さないため）
        return

def run_server():
    # 既存のポート競合を解決
    _kill_process_on_port(PORT)

    # アドレスの再利用を許可するカスタムサーバー
    class ReusableTCPServer(socketserver.TCPServer):
        allow_reuse_address = True

    try:
        with ReusableTCPServer(("", PORT), SettingsHandler) as httpd:
            print(f"📡 設定サーバー起動中: http://localhost:{PORT}")
            httpd.serve_forever()
    except Exception as e:
        print(f"❌ サーバー起動エラー: {e}")

def _kill_process_on_port(port):
    """指定したポートを使用しているプロセスを終了させる。"""
    import psutil
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            for conn in proc.connections(kind='inet'):
                if conn.laddr.port == port:
                    print(f"⚠️  ポート {port} を使用中のプロセス {proc.info['name']} (PID: {proc.info['pid']}) を終了させます...")
                    proc.terminate()
                    proc.wait(timeout=3)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
            continue

if __name__ == "__main__":
    run_server()
