# CLAUDE.md

Read `PROGRESS.md` first — it records where the project stands, what runs on
Raghav's machine, and what the next steps are. Update it whenever a step is
finished so the next session can pick up from there.

## Talking to Raghav

- Reply in **Hinglish** (roman script), the way he writes.
- He is new to the terminal. Give **one command at a time**, tell him exactly
  which window to paste it in, and ask for a screenshot when something fails.
- Long multi-line blocks get merged when he pastes them into PowerShell —
  prefer a single line joined with `;`.

## His setup (as of Aug 2026)

- Windows, PowerShell, Python 3.13 (Microsoft Store build) — working.
- **Git is not installed.** To get code onto his machine use the GitHub branch
  ZIP + `Invoke-WebRequest` + `Expand-Archive`, not `git clone`.
- Local copy:
  `C:\Users\pc\Desktop\mitra\voice-assistant-raghav-claude-input-not-supported-error-rwc3ua`
- No pip packages installed yet — `python run.py --text` works without any,
  because `anthropic`, `requests`, `speech_recognition` and `pyttsx3` are all
  imported lazily. Keep it that way: never move those to a top-level import.

## Project

Hinglish voice assistant. Entry point `run.py` (`--text`, repeatable `--once`).
`assistant/`: `config.py` (env settings), `speech.py` (STT/TTS), `skills.py`
(built-in commands), `brain.py` (Claude API + memory), `app.py` (main loop).

- Tests: `python -m unittest discover -s tests` — 22 offline tests, no mic, no
  API key, no network. Add a test with any behaviour change.
- Every optional dependency must degrade gracefully: missing mic falls back to
  text mode, missing key still runs built-in skills, unsupported stdin prints
  `INPUT_UNSUPPORTED_HINT` and exits 0 instead of raising.
- User-facing strings are Hinglish; code, comments and commit messages are
  English.

## Git

- Work on `claude/input-not-supported-error-rwc3ua`; pushes update PR #1.
- There is no `main` branch yet — PR #1's base is
  `claude/voice-assistant-tasks-6i6sr6`.
