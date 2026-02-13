"""
config.py — 設定値・定数管理

アプリケーション全体で使用する設定を一元管理します。
環境変数の読み込みも本モジュールで行います。
"""

import os
import tempfile
from pathlib import Path

from dotenv import load_dotenv

# ─── .env ファイルの読み込み ──────────────────────────────────
load_dotenv()

# ─── OpenAI API ───────────────────────────────────────────────
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
if not OPENAI_API_KEY:
    print(
        "⚠️  警告: OPENAI_API_KEY が設定されていません。\n"
        "   .env ファイルに OPENAI_API_KEY=sk-xxx を記載してください。"
    )

# Whisper API で使用するモデル
WHISPER_MODEL: str = "whisper-1"

# 清書に使用するモデル（GPT-4o を推奨）
POLISH_MODEL: str = "gpt-4o"

# ─── 録音パラメータ ──────────────────────────────────────────
# Whisper API は 16kHz モノラルを推奨
SAMPLE_RATE: int = 16_000          # Hz
CHANNELS: int = 1                  # モノラル
DTYPE: str = "int16"               # 16-bit PCM

# ─── 一時ファイル ────────────────────────────────────────────
TEMP_DIR: Path = Path(tempfile.gettempdir()) / "aqua_voice_clone"
TEMP_DIR.mkdir(parents=True, exist_ok=True)
TEMP_WAV_PATH: Path = TEMP_DIR / "recording.wav"

# ─── ホットキー定義 ──────────────────────────────────────────
# pynput で使用するキーの組み合わせ
# macOS: Option (= Alt) + Space
HOTKEY_MODIFIER = "alt"   # pynput の Key.alt / Key.alt_l
HOTKEY_TRIGGER = "space"  # pynput の Key.space

# ─── パス定義 ──────────────────────────────────────────────
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
PROMPTS_DIR: Path = PROJECT_ROOT / "prompts"
PROMPTS_DIR.mkdir(parents=True, exist_ok=True)

SETTINGS_FILE: Path = PROJECT_ROOT / "settings.json"
PID_FILE: Path = Path.expanduser(Path("~/.aqua_voice_clone.pid"))

# ─── デフォルト言語 ──────────────────────────────────────────
# Whisper API に渡す言語ヒント（日本語）
DEFAULT_LANGUAGE: str = "ja"

# ─── ペースト遅延 ────────────────────────────────────────────
# クリップボードコピー後、Cmd+V を送信するまでの待機時間（秒）
PASTE_DELAY: float = 0.1
