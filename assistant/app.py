"""Main assistant loop: listen -> understand -> act or answer -> speak."""

from __future__ import annotations

from . import skills
from .brain import Brain
from .config import Config
from .speech import Listener, Speaker, SpeechUnavailable

NOT_HEARD = [
    "Maine kuch suna nahi, dobara boliye.",
    "Aawaz clear nahi aayi, phir se boliye.",
]


class Assistant:
    def __init__(self, config: Config, text_mode: bool = False) -> None:
        self.config = config
        self.text_mode = text_mode
        self.speaker = Speaker(config) if not text_mode else None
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
                self.speaker = None

    # -- I/O ---------------------------------------------------------------

    def respond(self, text: str) -> None:
        if self.speaker is not None:
            self.speaker.say(text)
        else:
            print(f"🤖 {text}")

    def get_input(self) -> str | None:
        if self.text_mode:
            try:
                typed = input("🧑 ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return "exit"
            return typed or None
        return self.listener.listen() if self.listener else None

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

        if self.listener is not None:
            self.listener.calibrate()

        self.respond(
            f"Namaste {self.config.user_name}! Mai {self.config.assistant_name} hoon. "
            "Boliye, kya kaam hai?"
        )

        while True:
            try:
                text = self.get_input()
            except KeyboardInterrupt:
                print()
                self.respond("Band kar raha hoon. Bye!")
                return

            if not text:
                self._misses += 1
                if self._misses % 3 == 0 and not self.text_mode:
                    self.respond(NOT_HEARD[self._misses // 3 % len(NOT_HEARD)])
                continue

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
