"""Main assistant loop: listen -> understand -> act or answer -> speak."""

from __future__ import annotations

import sys
import time

from . import skills
from .brain import Brain
from .config import Config
from .speech import Listener, Speaker, SpeechUnavailable

NOT_HEARD = [
    "Maine kuch suna nahi, dobara boliye.",
    "Aawaz clear nahi aayi, phir se boliye.",
]

# Online compilers, notebooks aur CI mein keyboard input nahi hota — waha
# crash karne ke bajaye ye rasta batate hain.
INPUT_UNSUPPORTED_HINT = """Is jagah keyboard se type karna support nahi hai
(online compiler, Jupyter/Colab cell, ya bina terminal ke chalane par aisa hota hai).

Aise chalaiye:
  python run.py --once "time kya hua"      # ek command chala kar exit
  echo "help" | python run.py --text       # commands pipe kar dijiye
  python run.py                            # apne laptop ke terminal par, mic ke saath"""

# Mic tuta ho to listen() turant None deta hai. Itni baar aisa hone par
# hum text mode par chale jaate hain, warna loop khaali ghoomta rehta hai.
MAX_INSTANT_MIC_FAILURES = 5
INSTANT_FAILURE_SECONDS = 1.0


class InputUnavailable(RuntimeError):
    """Raised when stdin exists but this environment refuses interactive input."""


def stdin_can_be_read() -> bool:
    """True when sys.stdin is at least present and open."""
    stream = sys.stdin
    if stream is None or getattr(stream, "closed", False):
        return False
    try:
        return stream.readable()
    except Exception:
        return False


class Assistant:
    def __init__(self, config: Config, text_mode: bool = False, speak: bool | None = None) -> None:
        self.config = config
        self.text_mode = text_mode
        # Voice mode always speaks. Text mode stays silent unless --speak is
        # given — handy on a machine with speakers but no microphone.
        self._speak_requested = speak
        self.speaker = Speaker(config) if (not text_mode if speak is None else speak) else None
        self.brain = Brain(config)
        self.listener: Listener | None = None
        self._misses = 0

        if not text_mode:
            try:
                self.listener = Listener(config)
            except SpeechUnavailable as exc:
                print(f"[mic] {exc}")
                print("[mic] Text mode par switch kar raha hoon (type karke baat kijiye).\n")
                self.text_mode = True
                if not speak:
                    self.speaker = None

    # -- I/O ---------------------------------------------------------------

    def respond(self, text: str) -> None:
        if self.speaker is not None:
            self.speaker.say(text)
        else:
            print(f"🤖 {text}")

    def get_input(self) -> str | None:
        if self.text_mode:
            return self.read_typed()
        return self.listener.listen() if self.listener else None

    def read_typed(self) -> str | None:
        """One line from the keyboard (or a pipe). Raises InputUnavailable if
        this environment does not allow reading stdin at all."""
        if not stdin_can_be_read():
            raise InputUnavailable("sys.stdin is closed — input() yahan chal hi nahi sakta.")
        try:
            typed = input("🧑 ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return "exit"
        except Exception as exc:
            # Colab: StdinNotImplementedError. Online runners: "input not
            # supported". Detached process: RuntimeError("lost sys.stdin").
            raise InputUnavailable(f"{type(exc).__name__}: {exc}") from exc
        return typed or None

    def fall_back_to_text(self) -> bool:
        """Mic dead mid-run: switch to typing if possible. False = stop."""
        self.respond("Mic se kuch aa nahi raha.")
        self._misses = 0
        if not self._speak_requested:
            self.speaker = None
        if not stdin_can_be_read():
            print("[mic] Text mode bhi yahan nahi chalega.")
            print(INPUT_UNSUPPORTED_HINT)
            return False
        print("[mic] Text mode par switch kar raha hoon (type karke baat kijiye).\n")
        self.text_mode = True
        self.listener = None
        return True

    # -- wake word ---------------------------------------------------------

    def apply_wake_word(self, text: str) -> str | None:
        """Return the command with the wake word removed, or None to ignore it."""
        wake = self.config.wake_word
        if not wake or self.text_mode:
            return text
        lowered = text.lower()
        if wake not in lowered:
            return None
        index = lowered.index(wake) + len(wake)
        return text[index:].strip(" ,.-") or text

    # -- one turn ----------------------------------------------------------

    def handle(self, text: str) -> bool:
        """Process one command. Returns False when the assistant should stop."""
        result = skills.handle(text, self.config)
        if result is not None:
            self.respond(result.reply)
            return not result.should_exit

        # Nothing matched a built-in skill — ask Claude.
        self.respond(self.brain.ask(text))
        return True

    # -- loop --------------------------------------------------------------

    def run(self) -> None:
        self._print_banner()

        if self.text_mode and not stdin_can_be_read():
            print(INPUT_UNSUPPORTED_HINT)
            return

        if self.listener is not None:
            self.listener.calibrate()

        self.respond(
            f"Namaste {self.config.user_name}! Mai {self.config.assistant_name} hoon. "
            "Boliye, kya kaam hai?"
        )

        instant_failures = 0

        while True:
            started = time.monotonic()
            try:
                text = self.get_input()
            except KeyboardInterrupt:
                print()
                self.respond("Band kar raha hoon. Bye!")
                return
            except InputUnavailable as exc:
                print(f"\n[input] {exc}")
                print(INPUT_UNSUPPORTED_HINT)
                return

            if not text:
                self._misses += 1
                if self._misses % 3 == 0 and not self.text_mode:
                    self.respond(NOT_HEARD[self._misses // 3 % len(NOT_HEARD)])

                # Chup rehna normal hai (listen() timeout leta hai), par turant
                # None aana matlab mic hi nahi chal raha.
                if not self.text_mode and time.monotonic() - started < INSTANT_FAILURE_SECONDS:
                    instant_failures += 1
                    if instant_failures >= MAX_INSTANT_MIC_FAILURES and not self.fall_back_to_text():
                        return
                else:
                    instant_failures = 0
                continue

            instant_failures = 0

            self._misses = 0
            command = self.apply_wake_word(text)
            if command is None:
                continue

            try:
                if not self.handle(command):
                    return
            except KeyboardInterrupt:
                print()
                self.respond("Theek hai, ruk gaya.")
            except Exception as exc:  # keep the assistant alive on any skill error
                print(f"[error] {type(exc).__name__}: {exc}")
                self.respond("Kuch gadbad ho gayi, ek baar phir try kijiye.")

    def _print_banner(self) -> None:
        mode = "TEXT" if self.text_mode else "VOICE"
        print("=" * 60)
        print(f"  {self.config.assistant_name} — {self.config.user_name} ka voice assistant  [{mode} MODE]")
        print("=" * 60)
        if self.config.wake_word and not self.text_mode:
            print(f"Wake word: '{self.config.wake_word}' (har command se pehle boliye)")
        if not self.brain.available:
            print(f"[brain] {self.brain.unavailable_reason}")
        print("Band karne ke liye boliye/likhiye: bye | exit | band karo")
        print("Kya kar sakta hoon jaanne ke liye: help\n")
