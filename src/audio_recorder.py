"""
audio_recorder.py — マイク録音モジュール

sounddevice を使用してマイク入力をキャプチャし、
WAV ファイルとして一時保存します。

────────────────────────────────────────────────────
⚠️  macOS 権限に関する注意:
   「システム設定 > プライバシーとセキュリティ > マイク」で
   ターミナル（または IDE）にマイクへのアクセスを許可する
   必要があります。許可がない場合 PortAudioError が発生します。
────────────────────────────────────────────────────
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Optional

import numpy as np
import sounddevice as sd
from scipy.io import wavfile

from . import config


class AudioRecorder:
    """スレッドセーフなマイク録音クラス。

    使い方:
        recorder = AudioRecorder()
        recorder.start()   # 録音開始
        ...
        wav_path = recorder.stop()  # 録音停止 → WAV保存パスを返す
    """

    def __init__(
        self,
        sample_rate: int = config.SAMPLE_RATE,
        channels: int = config.CHANNELS,
        dtype: str = config.DTYPE,
        output_path: Path = config.TEMP_WAV_PATH,
    ) -> None:
        self._sample_rate = sample_rate
        self._channels = channels
        self._dtype = dtype
        self._output_path = output_path

        # 録音中フラグ & スレッド同期
        self._is_recording = threading.Event()
        self._lock = threading.Lock()

        # 録音データバッファ
        self._frames: list[np.ndarray] = []
        self._stream: Optional[sd.InputStream] = None

    # ─── Public API ──────────────────────────────────────────

    @property
    def is_recording(self) -> bool:
        """現在録音中かどうかを返す。"""
        return self._is_recording.is_set()

    def start(self) -> None:
        """録音を開始する。"""
        with self._lock:
            if self._is_recording.is_set():
                return  # 既に録音中なら何もしない

            self._frames.clear()
            self._is_recording.set()

            self._stream = sd.InputStream(
                samplerate=self._sample_rate,
                channels=self._channels,
                dtype=self._dtype,
                callback=self._audio_callback,
            )
            self._stream.start()

    def stop(self) -> Path:
        """録音を停止し、WAV ファイルのパスを返す。

        Returns:
            録音が保存された WAV ファイルの Path オブジェクト。
        """
        with self._lock:
            if not self._is_recording.is_set():
                raise RuntimeError("録音が開始されていません。")

            self._is_recording.clear()

            if self._stream is not None:
                self._stream.stop()
                self._stream.close()
                self._stream = None

            # バッファを結合して WAV に書き出し
            if not self._frames:
                raise RuntimeError("録音データが空です。")

            audio_data = np.concatenate(self._frames, axis=0)
            wavfile.write(
                str(self._output_path),
                self._sample_rate,
                audio_data,
            )

            return self._output_path

    # ─── Private ─────────────────────────────────────────────

    def _audio_callback(
        self,
        indata: np.ndarray,
        frames: int,
        time_info: object,
        status: sd.CallbackFlags,
    ) -> None:
        """sounddevice のコールバック。音声データをバッファに追記する。"""
        if status:
            print(f"⚠️  Audio callback status: {status}")
        if self._is_recording.is_set():
            self._frames.append(indata.copy())
