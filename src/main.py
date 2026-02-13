import logging
import os
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

from .audio_recorder import AudioRecorder
from .auto_paster import paste_text, type_placeholder, remove_placeholder
from .hotkey_listener import HotkeyListener
from .polisher import Polisher
from .process_manager import kill_existing_instance, save_current_pid, cleanup_pid
from .transcriber import Transcriber
from .visual_feedback import RecordingBar

# ─── ログ設定 ────────────────────────────────────────────────
_LOG_PATH = Path(__file__).resolve().parent.parent / "aqua_debug.log"
logging.basicConfig(
    filename=str(_LOG_PATH),
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] [PID:%(process)d] %(message)s',
    filemode='a' # 追記モード
)
logger = logging.getLogger(__name__)

def log_and_print(msg, level="info"):
    print(msg)
    if level == "info": logger.info(msg)
    elif level == "debug": logger.debug(msg)
    elif level == "error": logger.error(msg)
    elif level == "warning": logger.warning(msg)

class AquaVoiceClone:
    def __init__(self) -> None:
        log_and_print("🚀 AquaVoiceClone 初期化中...")
        self._recorder = AudioRecorder()
        self._transcriber = Transcriber()
        self._polisher = Polisher()
        self._hotkey_listener = HotkeyListener(on_toggle=self._on_hotkey_toggle)
        self._visual_feedback = RecordingBar()
        self._last_toggle_time = 0.0
        self._processing_lock = threading.Lock()
        log_and_print("✅ 初期化完了")

    def run(self) -> None:
        self._print_banner()
        self._hotkey_listener.start()
        signal.signal(signal.SIGINT, self._signal_handler)
        log_and_print("👂 ホットキー監視開始 (Option+Space)")
        try:
            self._hotkey_listener.join()
        except KeyboardInterrupt:
            self._shutdown()

    def _on_hotkey_toggle(self) -> None:
        now = time.time()
        if now - self._last_toggle_time < 0.5:
            return
        self._last_toggle_time = now

        if self._recorder.is_recording:
            log_and_print("⏹  ホットキー検知: 録音停止")
            self._stop_and_process()
        else:
            log_and_print("🎙  ホットキー検知: 録音開始")
            self._start_recording()

    def _start_recording(self) -> None:
        self._visual_feedback.start()
        log_and_print("🔴 録音中バー表示...")
        try:
            self._recorder.start()
            log_and_print("🎙 録音エンジン始動")
        except Exception as e:
            log_and_print(f"❌ 録音開始エラー: {e}", "error")

    def _stop_and_process(self) -> None:
        log_and_print("⚙️ 録音停止と処理パイプラインの準備中...")
        try:
            wav_path = self._recorder.stop()
            log_and_print(f"💾 WAV生成完了: {wav_path} ({wav_path.stat().st_size} bytes)")
            self._visual_feedback.start(mode="processing")
            type_placeholder()
            log_and_print("📝 プレースホルダー '...' を入力しました")
        except Exception as e:
            log_and_print(f"❌ 停止/準備エラー: {e}", "error")
            return

        thread = threading.Thread(
            target=self._process_pipeline,
            args=(wav_path,),
            daemon=True,
        )
        thread.start()
        log_and_print("🧵 処理スレッドを開始しました")

    def _process_pipeline(self, wav_path) -> None:
        log_and_print("🌀 パイプライン処理開始")
        with self._processing_lock:
            try:
                self._visual_feedback.update_progress(10)
                
                # Step 1: 文字起こし
                dict_hint = self._get_dict_hint()
                log_and_print(f"🔊 Whisper API 呼び出し中... (Hint: {dict_hint[:20]}...)")
                raw_text = self._transcriber.transcribe(wav_path, prompt=dict_hint)
                log_and_print(f"   [Debug] Whisper生データ: '{raw_text}'")

                if not raw_text or not raw_text.strip():
                    log_and_print("⚠️ 文字起こし結果が空です。", "warning")
                    self._visual_feedback.stop()
                    return

                self._visual_feedback.update_progress(40)

                # Step 2: 清書
                log_and_print("✨ GPT-4o による清書中...")
                self._visual_feedback.update_progress(50)
                polished_text = self._polisher.polish(raw_text)
                log_and_print(f"   [Debug] 清書後データ: '{polished_text}'")

                if not polished_text or not polished_text.strip():
                    log_and_print("⚠️ 清書結果が空です。原文を使用します。", "warning")
                    polished_text = raw_text

                self._visual_feedback.update_progress(90)

                # Step 3: 自動ペースト
                log_and_print(f"📋 貼り付け実行中... ({len(polished_text)}文字)")
                remove_placeholder()
                time.sleep(0.1)
                paste_text(polished_text)
                self._visual_feedback.update_progress(100)
                log_and_print("✅ 貼り付け完了")

                time.sleep(0.3)
                self._visual_feedback.stop()
                self._notify("Aqua Voice Clone", "完了", "テキストを貼り付けました。")
            except Exception as e:
                log_and_print(f"❌ パイプライン重大エラー: {e}", "error")
                import traceback
                logger.error(traceback.format_exc())
                self._visual_feedback.stop()

    def _get_dict_hint(self) -> str:
        import json
        dict_path = Path(__file__).resolve().parent.parent / "dictionary.json"
        if not dict_path.exists(): return ""
        try:
            with open(dict_path, "r", encoding="utf-8") as f:
                d = json.load(f)
                return ", ".join(list(d.values()))
        except: return ""

    def _notify(self, title: str, subtitle: str, message: str) -> None:
        if sys.platform != "darwin": return
        script = f'display notification "{message}" with title "{title}" subtitle "{subtitle}"'
        try: os.system(f"osascript -e '{script}'")
        except: pass

    def _signal_handler(self, signum, frame) -> None:
        log_and_print("🛑 SIGINT 受信、終了します")
        self._shutdown()

    def _shutdown(self) -> None:
        if self._recorder.is_recording:
            try: self._recorder.stop()
            except: pass
        self._hotkey_listener.stop()
        cleanup_pid()
        log_and_print("👋 シャットダウン完了")
        sys.exit(0)

    def _print_banner(self) -> None:
        print("🌊 Aqua Voice Clone 稼働中...")

def main() -> None:
    log_and_print("--- アプリ起動 ---")
    kill_existing_instance()
    save_current_pid()
    app = AquaVoiceClone()
    app.run()

if __name__ == "__main__":
    main()
