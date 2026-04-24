"""
transcriber.py — ローカル Whisper 文字起こしモジュール

ローカルの whisper モデルを使用して WAV ファイルを文字起こしします。
デフォルトでは日本語 (ja) に最適化されています。
"""

from __future__ import annotations

from pathlib import Path

import whisper

from . import config


class Transcriber:
    """ローカル Whisper を使った音声→テキスト変換。

    使い方:
        transcriber = Transcriber()
        text = transcriber.transcribe(Path("recording.wav"))
    """

    def __init__(
        self,
        model: str = config.WHISPER_MODEL,
        language: str = config.DEFAULT_LANGUAGE,
    ) -> None:
        self._whisper = whisper.load_model(model)
        self._model = model
        self._language = language

    def transcribe(self, audio_path: Path, prompt: str = "") -> str:
        """WAV ファイルを文字起こしする。"""
        if not audio_path.exists():
            raise FileNotFoundError(f"音声ファイルが見つかりません: {audio_path}")

        result = self._whisper.transcribe(
            str(audio_path),
            language=self._language,
            prompt=prompt or None,
            fp16=False,
        )
        transcript = str(result.get("text", "")).strip()

        if not transcript:
            return ""

        return transcript
