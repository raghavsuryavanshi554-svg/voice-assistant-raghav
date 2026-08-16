"""Microphone input (speech -> text) and spoken output (text -> speech).

Both halves degrade gracefully: if the audio libraries are missing, the
assistant still runs in text mode instead of crashing at import time.
"""

from __future__ import annotations

import re
import sys

from .config import Config

DEVANAGARI = re.compile(r"[ऀ-ॿ]")


class SpeechUnavailable(RuntimeError):
    """Raised when the microphone stack is not usable on this machine."""


class Speaker:
    """Speaks text out loud, falling back to printing if TTS is unavailable."""

    def __init__(self, config: Config) -> None:
        self.config = config
        self._engine = None
        try:
            import pyttsx3  # noqa: PLC0415 - optional dependency

            engine = pyttsx3.init()
            engine.setProperty("rate", config.tts_rate)
            self._pick_voice(engine)
            self._engine = engine
        except Exception as exc:  # pragma: no cover - depends on local audio stack
            print(f"[tts] Voice output off ({exc}). Replies will be printed only.", file=sys.stderr)

    def _pick_voice(self, engine) -> None:
        """Prefer a Hindi/Indian voice when one is installed."""
        try:
            voices = engine.getProperty("voices")
        except Exception:
            return

        hint = self.config.tts_voice_hint.lower()
        wanted = [hint] if hint else ["hindi", "india", "hi_in", "hi-in"]
        for voice in voices:
            haystack = f"{getattr(voice, 'name', '')} {getattr(voice, 'id', '')}".lower()
            if any(word and word in haystack for word in wanted):
                engine.setProperty("voice", voice.id)
                return

    def say(self, text: str) -> None:
        if not text:
            return
        print(f"🤖 {text}")
        if self._engine is None:
            return
        try:
            self._engine.say(text)
            self._engine.runAndWait()
        except Exception as exc:  # pragma: no cover - depends on local audio stack
            print(f"[tts] Could not speak: {exc}", file=sys.stderr)


class Listener:
    """Wraps SpeechRecognition + the default microphone."""

    def __init__(self, config: Config) -> None:
        self.config = config
        try:
            import speech_recognition as sr  # noqa: PLC0415 - optional dependency
        except ImportError as exc:
            raise SpeechUnavailable(
                "SpeechRecognition is not installed. Run: pip install -r requirements.txt"
            ) from exc

        self._sr = sr
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.8
        self.recognizer.dynamic_energy_threshold = config.energy_threshold == 0
        if config.energy_threshold > 0:
            self.recognizer.energy_threshold = config.energy_threshold

        try:
            self.microphone = sr.Microphone()
        except Exception as exc:  # OSError / AttributeError when PyAudio is missing
            raise SpeechUnavailable(
                "No usable microphone found. Install PyAudio and check your input device."
            ) from exc

    def calibrate(self) -> None:
        """Measure ambient noise once so silence detection behaves."""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
        except Exception as exc:  # pragma: no cover - depends on local audio stack
            print(f"[mic] Calibration skipped: {exc}", file=sys.stderr)

    def listen(self) -> str | None:
        """Record one utterance and return the transcript, or None if nothing was heard."""
        try:
            with self.microphone as source:
                print("🎙️  Sun raha hoon...")
                audio = self.recognizer.listen(
                    source,
                    timeout=self.config.listen_timeout,
                    phrase_time_limit=self.config.phrase_time_limit,
                )
        except self._sr.WaitTimeoutError:
            return None
        except Exception as exc:  # pragma: no cover - depends on local audio stack
            print(f"[mic] Recording failed: {exc}", file=sys.stderr)
            return None

        try:
            text = self.recognizer.recognize_google(audio, language=self.config.recognition_lang)
        except self._sr.UnknownValueError:
            return None
        except self._sr.RequestError as exc:
            print(f"[stt] Speech service unreachable: {exc}", file=sys.stderr)
            return None

        text = text.strip()
        if text:
            print(f"🗣️  {text}")
        return text or None


def has_devanagari(text: str) -> bool:
    return bool(DEVANAGARI.search(text))
