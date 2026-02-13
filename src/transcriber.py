"""
transcriber.py — Whisper API 文字起こしモジュール

OpenAI Whisper API を使用して WAV ファイルを文字起こしします。
デフォルトでは日本語 (ja) に最適化されています。
"""

from __future__ import annotations

from pathlib import Path

from openai import OpenAI

from . import config


class Transcriber:
    """OpenAI Whisper API を使った音声→テキスト変換。

    使い方:
        transcriber = Transcriber()
        text = transcriber.transcribe(Path("recording.wav"))
    """

    def __init__(
        self,
        api_key: str = config.OPENAI_API_KEY,
        model: str = config.WHISPER_MODEL,
        language: str = config.DEFAULT_LANGUAGE,
    ) -> None:
        self._client = OpenAI(api_key=api_key)
        self._model = model
        self._language = language

    def transcribe(self, audio_path: Path, prompt: str = "") -> str:
        """WAV ファイルを文字起こしする。"""
        if not audio_path.exists():
            raise FileNotFoundError(f"音声ファイルが見つかりません: {audio_path}")

        with open(audio_path, "rb") as audio_file:
            response = self._client.audio.transcriptions.create(
                model=self._model,
                file=audio_file,
                language=self._language,
                prompt=prompt,  # 用語ヒントを追加
                response_format="text",
            )

        transcript = str(response).strip()

        if not transcript:
            print("⚠️  文字起こし結果が空でした。音声が短すぎる可能性があります。")
            return ""

        return transcript
