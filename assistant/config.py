"""Configuration for the voice assistant.

Everything can be overridden with environment variables (see .env.example),
so no code changes are needed to retune the assistant.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _env(name: str, default: str) -> str:
    value = os.environ.get(name)
    return value if value not in (None, "") else default


def _env_float(name: str, default: float) -> float:
    try:
        return float(_env(name, str(default)))
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


@dataclass
class Config:
    # Identity
    assistant_name: str = field(default_factory=lambda: _env("ASSISTANT_NAME", "Mitra"))
    user_name: str = field(default_factory=lambda: _env("USER_NAME", "Raghav"))

    # Wake word. Empty = assistant replies to every utterance (simplest).
    # Set e.g. WAKE_WORD="mitra" to require "Mitra, aaj ka mausam batao".
    wake_word: str = field(default_factory=lambda: _env("WAKE_WORD", "").lower().strip())

    # Speech recognition language sent to Google Web Speech.
    # "en-IN" handles English + most Hinglish well; "hi-IN" returns Devanagari.
    # The command matcher understands both, so either setting works.
    recognition_lang: str = field(default_factory=lambda: _env("RECOGNITION_LANG", "en-IN"))

    # Microphone tuning
    listen_timeout: float = field(default_factory=lambda: _env_float("LISTEN_TIMEOUT", 8.0))
    phrase_time_limit: float = field(default_factory=lambda: _env_float("PHRASE_TIME_LIMIT", 12.0))
    energy_threshold: int = field(default_factory=lambda: _env_int("ENERGY_THRESHOLD", 0))

    # Text to speech
    tts_rate: int = field(default_factory=lambda: _env_int("TTS_RATE", 170))
    tts_voice_hint: str = field(default_factory=lambda: _env("TTS_VOICE_HINT", ""))

    # Claude brain
    anthropic_api_key: str = field(default_factory=lambda: _env("ANTHROPIC_API_KEY", ""))
    model: str = field(default_factory=lambda: _env("CLAUDE_MODEL", "claude-opus-5"))
    max_tokens: int = field(default_factory=lambda: _env_int("CLAUDE_MAX_TOKENS", 800))
    effort: str = field(default_factory=lambda: _env("CLAUDE_EFFORT", "low"))
    memory_turns: int = field(default_factory=lambda: _env_int("MEMORY_TURNS", 12))

    # Where notes / todos / conversation log live
    data_dir: Path = field(
        default_factory=lambda: Path(_env("ASSISTANT_DATA_DIR", str(Path.home() / ".voice-assistant-raghav")))
    )

    def ensure_data_dir(self) -> Path:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        return self.data_dir

    @property
    def notes_file(self) -> Path:
        return self.data_dir / "notes.txt"

    @property
    def todo_file(self) -> Path:
        return self.data_dir / "todos.json"


def load_dotenv(path: str | os.PathLike[str] = ".env") -> None:
    """Load KEY=VALUE lines from a .env file without adding a dependency.

    Existing environment variables always win, so `ANTHROPIC_API_KEY=... python run.py`
    keeps working.
    """
    env_path = Path(path)
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)
