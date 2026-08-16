"""Offline tests — no microphone, no API key, no network needed.

Run: python -m unittest discover -s tests
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from assistant import skills  # noqa: E402
from assistant.app import Assistant, InputUnavailable  # noqa: E402
from assistant.brain import Brain  # noqa: E402
from assistant.config import Config  # noqa: E402


def make_config(tmp: Path) -> Config:
    config = Config()
    config.data_dir = tmp
    config.anthropic_api_key = ""
    return config


class RoutingTests(unittest.TestCase):
    """Every command must reach the skill the user expects."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self._tmp.name))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def reply(self, command: str) -> str | None:
        result = skills.handle(command, self.config)
        return None if result is None else result.reply

    def test_time_and_date(self):
        self.assertIn("ho rahe hain", self.reply("time kya hua"))
        self.assertIn("Aaj", self.reply("aaj ki tarikh batao"))
        self.assertIn("ho rahe hain", self.reply("कितने बजे हैं"))

    def test_exit_command_sets_flag(self):
        result = skills.handle("band karo", self.config)
        self.assertTrue(result.should_exit)

    def test_calculator(self):
        self.assertIn("100", self.reply("25 into 4 kitna hota hai"))
        self.assertIn("15", self.reply("calculate 120 divided by 8"))
        self.assertIn("72", self.reply("12 + 30 * 2"))

    def test_word_problems_go_to_claude(self):
        """Anything the calculator can't evaluate must fall through, not error."""
        self.assertIsNone(self.reply("Mumbai se Delhi kitna door hai"))
        self.assertIsNone(self.reply("mujhe 5 tips do padhai ke liye"))

    def test_notes_roundtrip(self):
        self.assertIn("Note kar liya", self.reply("note karo kal 5 baje meeting hai"))
        self.assertIn("kal 5 baje meeting hai", self.reply("mere notes sunao"))

    def test_todo_lifecycle(self):
        self.reply("task add karo doodh lana")
        self.reply("task add karo bank jana")
        self.assertIn("doodh lana", self.reply("mere kaam batao"))
        self.assertIn("bank jana", self.reply("task 2 done"))
        self.assertIn("1 task", self.reply("mere kaam batao"))

    def test_word_boundaries_prevent_false_matches(self):
        """'do' inside 'download' must not be stripped, 'hi' must not greet."""
        self.assertEqual(skills._strip_words("download karo", ["do", "karo"]), "download")
        self.assertFalse(skills._has_any("yahi hai", ["hi"]))
        self.assertTrue(skills._has_any("hi there", ["hi"]))

    def test_safe_eval_rejects_code(self):
        with self.assertRaises(Exception):
            skills._safe_eval("__import__('os').system('ls')")

    @patch("webbrowser.open")
    def test_website_and_search(self, browser):
        self.assertIn("Youtube", self.reply("youtube kholo"))
        browser.assert_called_with("https://www.youtube.com")

        self.reply("search karo python tutorials")
        self.assertIn("python+tutorials", browser.call_args[0][0])

        self.reply("arijit singh ka gaana chalao")
        self.assertIn("youtube.com/results", browser.call_args[0][0])
        self.assertIn("arijit+singh", browser.call_args[0][0])


class InputTests(unittest.TestCase):
    """The assistant must survive environments where typing is not allowed."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self._tmp.name))
        self.assistant = Assistant(self.config, text_mode=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_unsupported_input_stops_instead_of_crashing(self):
        """Colab / online compilers raise on input() — that must not escape run()."""

        class StdinNotImplementedError(Exception):
            pass

        with patch("builtins.input", side_effect=StdinNotImplementedError("input not supported")):
            with self.assertRaises(InputUnavailable):
                self.assistant.read_typed()
            self.assistant.run()  # must return cleanly, not raise

    def test_closed_stdin_is_reported_before_the_loop(self):
        with patch("assistant.app.sys.stdin", None):
            with self.assertRaises(InputUnavailable):
                self.assistant.read_typed()
            self.assistant.run()

    def test_piped_commands_still_work(self):
        with patch("builtins.input", side_effect=["time kya hua", EOFError()]):
            self.assistant.run()

    def test_eof_ends_the_session(self):
        with patch("builtins.input", side_effect=EOFError()):
            self.assertEqual(self.assistant.read_typed(), "exit")

    def test_text_mode_is_silent_by_default(self):
        self.assertIsNone(self.assistant.speaker)

    def test_speak_flag_gives_text_mode_a_voice(self):
        """Speakers but no mic: type the command, hear the answer."""
        assistant = Assistant(self.config, text_mode=True, speak=True)
        self.assertIsNotNone(assistant.speaker)

        assistant.speaker = MagicMock()
        assistant.handle("time kya hua")
        assistant.speaker.say.assert_called_once()
        self.assertIn("ho rahe hain", assistant.speaker.say.call_args[0][0])

    def test_dead_mic_falls_back_to_text_instead_of_spinning(self):
        """listen() returning None instantly = broken mic, not silence."""
        assistant = Assistant(self.config, text_mode=True)
        listener = MagicMock()
        listener.listen.return_value = None
        assistant.text_mode = False
        assistant.listener = listener

        with patch("builtins.input", side_effect=["exit"]):
            assistant.run()

        self.assertTrue(assistant.text_mode)
        self.assertLess(listener.listen.call_count, 10)


class WikipediaTests(unittest.TestCase):
    def test_summary_uses_search_when_title_misses(self):
        def fake_get(url, **kwargs):
            response = MagicMock()
            response.status_code = 200
            if "summary/Albert_Einstein" in url:
                response.json.return_value = {
                    "type": "standard",
                    "extract": "Einstein was a physicist. He developed relativity. He won a Nobel Prize.",
                }
            elif "summary/" in url:
                response.status_code = 404
            else:
                response.json.return_value = ["einstien", ["Albert Einstein"], [], []]
            return response

        with patch("requests.Session.get", side_effect=fake_get):
            summary = skills._wikipedia_summary("einstien")

        self.assertEqual(summary, "Einstein was a physicist. He developed relativity.")


class WeatherTests(unittest.TestCase):
    def test_weather_is_spoken_as_a_sentence(self):
        response = MagicMock()
        response.status_code = 200
        response.text = "Sunny|+34°C|+39°C|55%|12km/h"
        with patch("requests.get", return_value=response):
            reply = skills.skill_weather("delhi ka mausam kaisa hai", Config()).reply
        self.assertIn("Delhi", reply)
        self.assertIn("+34°C", reply)

    def test_network_failure_is_handled(self):
        with patch("requests.get", side_effect=OSError("no network")):
            reply = skills.skill_weather("mausam batao", Config()).reply
        self.assertIn("nahi mil pa rahi", reply)


class BrainTests(unittest.TestCase):
    def build_brain(self, response) -> Brain:
        config = Config()
        config.anthropic_api_key = "test-key"
        with patch.dict(sys.modules, {"anthropic": MagicMock()}):
            brain = Brain(config)
        brain.client = MagicMock()
        brain.client.beta.messages.create.return_value = response

        # Stand-in for the anthropic module with real exception classes,
        # so isinstance() checks in the error handler behave like production.
        stub = MagicMock()
        for name in ("BadRequestError", "AuthenticationError", "RateLimitError", "APIConnectionError"):
            setattr(stub, name, type(name, (Exception,), {}))
        brain._anthropic = stub
        return brain

    @staticmethod
    def text_response(text: str):
        block = MagicMock()
        block.type = "text"
        block.text = text
        response = MagicMock()
        response.content = [block]
        response.stop_reason = "end_turn"
        return response

    def test_answer_is_remembered(self):
        brain = self.build_brain(self.text_response("Paris France ki rajdhani hai."))
        self.assertIn("Paris", brain.ask("France ki rajdhani kya hai"))
        self.assertEqual(len(brain.history), 2)
        self.assertEqual(brain.history[0]["role"], "user")

    def test_refusal_does_not_poison_history(self):
        refusal = MagicMock()
        refusal.content = []
        refusal.stop_reason = "refusal"
        brain = self.build_brain(refusal)
        self.assertIn("nahi de sakta", brain.ask("kuch bhi"))
        self.assertEqual(brain.history, [])

    def test_api_error_does_not_crash(self):
        brain = self.build_brain(self.text_response("ok"))
        brain.client.beta.messages.create.side_effect = RuntimeError("boom")
        self.assertIn("dikkat", brain.ask("hello"))
        self.assertEqual(brain.history, [])

    def test_memory_is_trimmed_and_starts_on_user(self):
        brain = self.build_brain(self.text_response("ok"))
        brain.config.memory_turns = 2
        for i in range(6):
            brain.ask(f"sawaal {i}")
        self.assertLessEqual(len(brain.history), 4)
        self.assertEqual(brain.history[0]["role"], "user")

    def test_missing_key_reports_instead_of_crashing(self):
        config = Config()
        config.anthropic_api_key = ""
        brain = Brain(config)
        self.assertFalse(brain.available)
        self.assertIn("ANTHROPIC_API_KEY", brain.ask("kuch bhi"))


if __name__ == "__main__":
    unittest.main()
