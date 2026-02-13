"""
polisher.py — AI テキスト清書モジュール

文字起こし結果を GPT-4o に渡し、
自然な文章・句読点補完・誤字脱字修正を行います。
"""

from __future__ import annotations

from openai import OpenAI

from . import config

# ─── 定数定義 ──────────────────────────────────────────────────
from pathlib import Path

# prompt.txt は prompts/ ディレクトリ内に移行済み
_PROJECT_ROOT = config.PROJECT_ROOT

# フォールバック用デフォルトプロンプト
_DEFAULT_PROMPT = """\
あなたは現役医師の電子カルテ記載アシスタントです。
入力されたテキストを必ず SOAP 形式（S/O/A/P）に変換して出力してください。
前置きや挨拶は不要。出力は SOAP の内容のみ。
"""


import json

def _get_active_prompt_path() -> Path:
    """settings.json から現在アクティブなプロンプトのパスを取得する。"""
    default_path = config.PROMPTS_DIR / "SOAP_Medical.txt"
    if not config.SETTINGS_FILE.exists():
        return default_path

    try:
        with open(config.SETTINGS_FILE, "r", encoding="utf-8") as f:
            settings = json.load(f)
            prompt_name = settings.get("active_prompt", "SOAP_Medical.txt")
            return config.PROMPTS_DIR / prompt_name
    except Exception:
        return default_path

def _load_system_prompt() -> str:
    """現在アクティブなプロンプトファイルから内容を読み込む。"""
    prompt_path = _get_active_prompt_path()
    try:
        if prompt_path.exists():
            content = prompt_path.read_text(encoding="utf-8").strip()
            if content:
                print(f"   [Debug] ✅ プロンプト読み込み成功: {prompt_path.name}")
                return content
    except Exception as e:
        print(f"   [Debug] ⚠️ プロンプト読み込みエラー ({prompt_path.name}): {e}")

    return _DEFAULT_PROMPT


class Polisher:
    """音声認識テキストを自然な文章に清書するクラス。

    使い方:
        polisher = Polisher()
        clean = polisher.polish("えーと今日はですねまあ天気がいいので散歩に行きました")
        # → "今日は天気がいいので、散歩に行きました。"
    """

    def __init__(
        self,
        api_key: str = config.OPENAI_API_KEY,
        model: str = config.POLISH_MODEL,
    ) -> None:
        self._client = OpenAI(api_key=api_key)
        self._model = model
        self._system_prompt = _load_system_prompt()

    def reload_prompt(self) -> None:
        """システムプロンプトを再読み込みする。"""
        self._system_prompt = _load_system_prompt()

    def polish(self, raw_text: str) -> str:
        """音声認識テキストを清書する。"""
        if not raw_text.strip():
            return ""

        self.reload_prompt()
        
        # 1. 辞書の読み込み
        dictionary = self._load_dictionary_data()
        
        # 2. 清書前に辞書置換を適用 (Whisper の誤変換対策)
        replaced_text = self._apply_dictionary_to_text(raw_text, dictionary)

        # 3. AI へのシステムプロンプト構築 (辞書情報を注入)
        dict_instructions = ""
        if dictionary:
            dict_str = ", ".join([f"'{k}'->'{v}'" for k, v in dictionary.items()])
            dict_instructions = f"\n\n重要: 以下の用語変換を必ず守ってください: {dict_str}"

        full_system_prompt = self._system_prompt + dict_instructions

        # 4. AI による清書
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": full_system_prompt},
                    {"role": "user", "content": replaced_text},
                ],
                temperature=0.3,
                max_tokens=2048,
            )
            polished = response.choices[0].message.content
            if not polished:
                print("   [Polish] ⚠️ AI の返答が空でした。")
                polished = replaced_text
        except Exception as e:
            print(f"   [Polish] ❌ API エラー: {e}")
            polished = replaced_text

        # 5. AI 出力後にもう一度辞書を適用 (強制反映)
        final_text = self._apply_dictionary_to_text(polished.strip(), dictionary)
        
        return final_text

    def _load_dictionary_data(self) -> dict:
        """dictionary.json を読み込む。"""
        dict_path = _PROJECT_ROOT / "dictionary.json"
        if not dict_path.exists():
            return {}
        try:
            with open(dict_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"   [Dict] ⚠️ 辞書読み込みエラー: {e}")
            return {}

    def _apply_dictionary_to_text(self, text: str, dictionary: dict) -> str:
        """与えられた辞書に基づいてテキストを置換する。"""
        if not dictionary:
            return text
        
        new_text = text
        for key, value in dictionary.items():
            if key in new_text:
                new_text = new_text.replace(key, value)
                # ログは一回だけ出す（無限ループ防止やノイズ軽減のため詳細は出さない）
        return new_text
