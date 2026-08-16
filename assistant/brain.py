"""The Claude-powered brain: answers anything the built-in skills don't cover.

Keeps a short rolling memory so follow-up questions ("aur uske baad?") work.
"""

from __future__ import annotations

import sys

from .config import Config

SYSTEM_PROMPT = """You are {assistant_name}, a voice assistant for {user_name}.

Your reply is going to be SPOKEN OUT LOUD by a text-to-speech engine, so:
- Answer in the same language style the user used. If they speak Hinglish
  (Hindi words in Roman script), reply in Hinglish. If they speak English,
  reply in English. If they use Devanagari, reply in Devanagari.
- Keep it short: 1-3 sentences for normal questions. No preamble, no filler.
- Plain speech only. Never use markdown, bullet points, asterisks, code blocks,
  emoji, or URLs — they sound like noise when read aloud.
- Write numbers, dates and units the way a person would say them.
- If the user asks for something you genuinely cannot do (control hardware,
  send messages, access their files), say so plainly in one sentence and offer
  the closest thing you can do.
- If a question needs a longer answer, give the key point first and offer to
  explain more.
"""


class Brain:
    """Thin wrapper over the Claude Messages API with conversation memory."""

    def __init__(self, config: Config) -> None:
        self.config = config
        self.history: list[dict] = []
        self.client = None
        self._use_fallbacks = True
        self._error: str | None = None

        if not config.anthropic_api_key:
            self._error = (
                "ANTHROPIC_API_KEY set nahi hai, isliye sirf built-in commands kaam karenge. "
                "Key set karne ke liye .env file dekhiye."
            )
            return

        try:
            import anthropic  # noqa: PLC0415 - optional dependency

            self._anthropic = anthropic
            self.client = anthropic.Anthropic(api_key=config.anthropic_api_key)
        except ImportError:
            self._error = "anthropic package install nahi hai. Chalaiye: pip install -r requirements.txt"

    @property
    def available(self) -> bool:
        return self.client is not None

    @property
    def unavailable_reason(self) -> str:
        return self._error or "Claude abhi available nahi hai."

    def reset(self) -> None:
        self.history.clear()

    def ask(self, question: str) -> str:
        if not self.available:
            return self.unavailable_reason

        self.history.append({"role": "user", "content": question})
        self._trim()

        try:
            response = self._create(self.history)
        except Exception as exc:  # network error, auth error, rate limit...
            self.history.pop()
            return self._friendly_error(exc)

        # A safety classifier can decline the request: HTTP 200, empty content.
        if getattr(response, "stop_reason", None) == "refusal":
            self.history.pop()
            return "Is sawaal ka jawab mai nahi de sakta. Kuch aur poochhiye."

        answer = self._extract_text(response)
        if not answer:
            self.history.pop()
            return "Mujhe iska jawab nahi mila, thoda alag tarike se poochhiye."

        self.history.append({"role": "assistant", "content": answer})
        return answer

    # -- internals ---------------------------------------------------------

    def _create(self, messages: list[dict]):
        system = SYSTEM_PROMPT.format(
            assistant_name=self.config.assistant_name,
            user_name=self.config.user_name,
        )
        params = {
            "model": self.config.model,
            "max_tokens": self.config.max_tokens,
            "system": system,
            "messages": messages,
            "thinking": {"type": "adaptive"},
            "output_config": {"effort": self.config.effort},
        }

        # Server-side fallbacks re-run a declined request on a fallback model
        # inside the same call. Skip it permanently if this SDK/model rejects it.
        if self._use_fallbacks:
            try:
                return self.client.beta.messages.create(
                    **params,
                    betas=["server-side-fallback-2026-07-01"],
                    fallbacks="default",
                )
            except (TypeError, AttributeError, self._anthropic.BadRequestError):
                self._use_fallbacks = False
                print("[brain] Server-side fallbacks unavailable, continuing without them.", file=sys.stderr)

        return self.client.messages.create(**params)

    @staticmethod
    def _extract_text(response) -> str:
        parts = [block.text for block in getattr(response, "content", []) if getattr(block, "type", "") == "text"]
        return " ".join(part.strip() for part in parts if part).strip()

    def _friendly_error(self, exc: Exception) -> str:
        anthropic = getattr(self, "_anthropic", None)
        try:
            if anthropic is not None:
                if isinstance(exc, anthropic.AuthenticationError):
                    return "API key galat lag rahi hai. .env file mein ANTHROPIC_API_KEY check kijiye."
                if isinstance(exc, anthropic.RateLimitError):
                    return "Abhi requests ki limit lag gayi hai, thodi der baad try kijiye."
                if isinstance(exc, anthropic.APIConnectionError):
                    return "Internet connection nahi mil raha, connection check kar lijiye."
        except (AttributeError, TypeError):
            pass  # SDK version without these classes — fall through to the generic message
        print(f"[brain] {type(exc).__name__}: {exc}", file=sys.stderr)
        return "Jawab laane mein dikkat aa gayi. Ek baar phir se poochhiye."

    def _trim(self) -> None:
        """Keep only the most recent turns, always starting on a user message."""
        limit = max(2, self.config.memory_turns * 2)
        if len(self.history) > limit:
            self.history = self.history[-limit:]
        while self.history and self.history[0]["role"] != "user":
            self.history.pop(0)
