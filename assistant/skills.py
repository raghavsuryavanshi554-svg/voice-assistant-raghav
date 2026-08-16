"""Built-in skills: the deterministic commands the assistant handles itself.

Anything that does not match a skill here is passed on to Claude (see brain.py).
Each keyword list carries both romanized Hinglish and Devanagari spellings, so
the assistant works whether speech recognition returns "samay kya hua" or
"समय क्या हुआ".
"""

from __future__ import annotations

import ast
import json
import operator
import platform
import random
import re
import subprocess
import webbrowser
from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from .config import Config


@dataclass
class SkillResult:
    reply: str
    should_exit: bool = False


Handler = Callable[[str, Config], SkillResult | None]

# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _pattern(phrase: str) -> str:
    """Whole-phrase pattern so 'do' never matches inside 'download'."""
    return rf"(?<!\w){re.escape(phrase.strip())}(?!\w)"


def _has_any(text: str, words: list[str]) -> bool:
    return any(word.strip() and re.search(_pattern(word), text) for word in words)


def _strip_words(text: str, words: list[str]) -> str:
    out = text
    for word in sorted(words, key=len, reverse=True):
        if word.strip():
            out = re.sub(_pattern(word), " ", out)
    return re.sub(r"\s+", " ", out).strip(" .,!?|-")


# --------------------------------------------------------------------------
# keyword vocabulary (Hinglish + Devanagari + English)
# --------------------------------------------------------------------------

EXIT_WORDS = ["exit", "quit", "band karo", "bandh karo", "bye", "goodbye", "alvida",
              "so jao", "बंद करो", "अलविदा", "बाय"]
GREET_WORDS = ["hello", "hi", "hey", "namaste", "namaskar", "kaise ho", "kaisi ho",
               "नमस्ते", "नमस्कार", "हैलो", "कैसे हो"]
TIME_WORDS = ["time kya", "kya time", "samay kya", "kitne baje", "what time", "the time",
              "समय", "टाइम", "कितने बजे"]
DATE_WORDS = ["date kya", "kya date", "aaj ki tarikh", "tarikh", "what date", "the date",
               "aaj konsa din", "kaunsa din", "तारीख", "आज का दिन", "कौन सा दिन"]
OPEN_WORDS = ["open ", "kholo", "khol do", "khol", "खोलो", "खोल"]
SEARCH_WORDS = ["search karo", "search kar", "google karo", "google kar", "dhundo",
                "dhoondo", "khojo", "search for", "google for", "सर्च", "खोजो", "ढूंढो"]
WIKI_WORDS = ["wikipedia", "kaun hai", "kaun the", "kya hai", "kya hota hai", "who is",
              "what is", "विकिपीडिया", "कौन है", "क्या है"]
PLAY_WORDS = ["play ", "chalao", "chala do", "bajao", "gaana", "song", "चलाओ", "बजाओ", "गाना"]
WEATHER_WORDS = ["weather", "mausam", "mosam", "temperature", "garmi", "barish", "मौसम", "बारिश"]
NOTE_WORDS = ["note kar", "note karo", "note likh", "likh lo", "yaad rakh", "remember that",
              "make a note", "नोट", "याद रख", "लिख लो"]
NOTE_READ_WORDS = ["notes padho", "notes sunao", "mere notes", "read my notes", "show notes",
                   "नोट्स सुनाओ", "नोट्स पढ़ो"]
TODO_ADD_WORDS = ["task add", "todo add", "kaam add", "task jodo", "add task", "add todo",
                  "reminder set", "टास्क जोड़ो", "काम जोड़ो"]
TODO_LIST_WORDS = ["task list", "todo list", "mere kaam", "kaam batao", "show tasks",
                   "list tasks", "टास्क बताओ", "काम बताओ"]
TODO_DONE_WORDS = ["task done", "task complete", "kaam ho gaya", "task hata", "remove task",
                   "काम हो गया", "टास्क हटाओ"]
CALC_WORDS = ["calculate", "calculation", "hisab", "hisaab", "plus", "minus", "multiply",
              "multiplied by", "divide", "divided by", "into", "times", "power", "square",
              "jod", "jama", "ghata", "guna", "bhag", "kitna hota", "kitne hote",
              "गुणा", "जोड़", "घटा", "भाग"]
JOKE_WORDS = ["joke", "chutkula", "hasao", "funny", "चुटकुला", "जोक", "हंसाओ"]
SCREENSHOT_WORDS = ["screenshot", "screen shot", "स्क्रीनशॉट"]
HELP_WORDS = ["kya kar sakte", "kya kar sakti", "what can you do", "help", "madad",
              "commands", "मदद", "क्या कर सकते"]

WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "mail": "https://mail.google.com",
    "github": "https://github.com",
    "whatsapp": "https://web.whatsapp.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "twitter": "https://twitter.com",
    "linkedin": "https://www.linkedin.com",
    "chatgpt": "https://chat.openai.com",
    "claude": "https://claude.ai",
    "stackoverflow": "https://stackoverflow.com",
    "stack overflow": "https://stackoverflow.com",
    "netflix": "https://www.netflix.com",
    "amazon": "https://www.amazon.in",
    "flipkart": "https://www.flipkart.com",
    "maps": "https://maps.google.com",
    "news": "https://news.google.com",
    "spotify": "https://open.spotify.com",
}

LOCAL_APPS = {
    "Windows": {
        "notepad": "notepad",
        "calculator": "calc",
        "calc": "calc",
        "paint": "mspaint",
        "explorer": "explorer",
        "cmd": "cmd",
        "terminal": "cmd",
    },
    "Darwin": {
        "notes": "Notes",
        "calculator": "Calculator",
        "calc": "Calculator",
        "finder": "Finder",
        "terminal": "Terminal",
        "safari": "Safari",
    },
    "Linux": {
        "calculator": "gnome-calculator",
        "calc": "gnome-calculator",
        "terminal": "x-terminal-emulator",
        "files": "nautilus",
        "editor": "gedit",
    },
}

JOKES = [
    "Teacher: tum bade hokar kya banoge? Bachcha: mai bada hokar chhota nahi banunga!",
    "Doctor ne kaha exercise karo. Maine phone uthaya aur doctor ko block kar diya. Ab tension hi nahi.",
    "Programmer ki wife boli: doodh lekar aana, agar ande ho to ek dozen lena. Wo 12 doodh lekar aaya.",
    "Mai roz subah 5 baje uthta hoon... phir 9 baje tak sochta hoon ki 5 baje kyun utha.",
    "WiFi aur rishtedaar dono ek jaise hote hain — signal tabhi milta hai jab kaam ho.",
]

SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.FloorDiv: operator.floordiv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

WORD_MATH = {
    "plus": "+", "add": "+", "jod": "+", "jama": "+", "जोड़": "+",
    "minus": "-", "subtract": "-", "ghata": "-", "घटा": "-",
    "into": "*", "times": "*", "multiplied by": "*", "multiply": "*", "guna": "*", "गुणा": "*",
    "divided by": "/", "divide": "/", "bhag": "/", "भाग": "/",
    "power": "**", "ka square": "**2",
}


def _safe_eval(expression: str) -> float:
    """Evaluate an arithmetic expression without exposing eval() to the model/user."""

    def _walk(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _walk(node.body)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return float(node.value)
            raise ValueError("only numbers are allowed")
        if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPS:
            return SAFE_OPS[type(node.op)](_walk(node.left), _walk(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_OPS:
            return SAFE_OPS[type(node.op)](_walk(node.operand))
        raise ValueError("unsupported expression")

    return _walk(ast.parse(expression, mode="eval"))


# --------------------------------------------------------------------------
# skill handlers
# --------------------------------------------------------------------------


def skill_exit(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, EXIT_WORDS):
        return None
    return SkillResult(f"Theek hai {config.user_name}, mai band ho raha hoon. Milte hain!", should_exit=True)


def skill_greet(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, GREET_WORDS):
        return None
    hour = datetime.now().hour
    if hour < 12:
        wish = "Good morning"
    elif hour < 17:
        wish = "Good afternoon"
    else:
        wish = "Good evening"
    return SkillResult(f"{wish} {config.user_name}! Mai {config.assistant_name} hoon. Boliye, kya karna hai?")


def skill_help(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, HELP_WORDS):
        return None
    return SkillResult(
        "Mai ye sab kar sakta hoon: time aur date bata sakta hoon, website ya app khol sakta hoon, "
        "Google aur Wikipedia par search kar sakta hoon, YouTube par gaana chala sakta hoon, "
        "mausam bata sakta hoon, notes aur tasks yaad rakh sakta hoon, calculation kar sakta hoon, "
        "screenshot le sakta hoon, aur baaki har sawaal ka jawab de sakta hoon. Band karne ke liye boliye 'bye'."
    )


def skill_time(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, TIME_WORDS):
        return None
    return SkillResult(f"Abhi {datetime.now().strftime('%I:%M %p')} ho rahe hain.")


def skill_date(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, DATE_WORDS):
        return None
    now = datetime.now()
    return SkillResult(f"Aaj {now.strftime('%A, %d %B %Y')} hai.")


def skill_open(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, OPEN_WORDS):
        return None

    target = _strip_words(text, OPEN_WORDS + ["please", "zara", "karo", "kar do", "do"])

    for name, url in WEBSITES.items():
        if name in target:
            webbrowser.open(url)
            return SkillResult(f"{name.title()} khol raha hoon.")

    apps = LOCAL_APPS.get(platform.system(), {})
    for name, command in apps.items():
        if name in target:
            if _launch_app(command):
                return SkillResult(f"{name.title()} khol raha hoon.")
            return SkillResult(f"{name.title()} kholne mein dikkat aa gayi.")

    if not target:
        return SkillResult("Kya kholna hai? Jaise boliye: YouTube kholo.")

    # Looks like a domain? Open it directly, otherwise search for it.
    if re.match(r"^[\w-]+\.[a-z]{2,}$", target):
        webbrowser.open(f"https://{target}")
        return SkillResult(f"{target} khol raha hoon.")

    webbrowser.open(f"https://www.google.com/search?q={_quote(target)}")
    return SkillResult(f"'{target}' mere paas save nahi hai, isliye Google par khol diya.")


def _launch_app(command: str) -> bool:
    system = platform.system()
    try:
        if system == "Windows":
            subprocess.Popen(command, shell=True)  # noqa: S602 - command comes from our own map
        elif system == "Darwin":
            subprocess.Popen(["open", "-a", command])
        else:
            subprocess.Popen([command])
        return True
    except Exception:
        return False


def _quote(text: str) -> str:
    from urllib.parse import quote_plus

    return quote_plus(text)


def skill_search(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, SEARCH_WORDS):
        return None
    query = _strip_words(
        text,
        SEARCH_WORDS + ["google", "internet", "par", "pe", "for", "about", "ke bare mein", "bare mein"],
    )
    if not query:
        return SkillResult("Kya search karna hai?")
    webbrowser.open(f"https://www.google.com/search?q={_quote(query)}")
    return SkillResult(f"Google par '{query}' search kar raha hoon.")


def skill_wikipedia(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, WIKI_WORDS):
        return None

    topic = _strip_words(
        text,
        WIKI_WORDS + ["wikipedia par", "wikipedia se", "batao", "bata do", "mujhe", "the", "a", "an", "ke bare mein"],
    )
    if not topic:
        return None  # bare "kya hai?" -> let Claude handle it

    summary = _wikipedia_summary(topic)
    if not summary:
        return None  # not found -> Claude answers instead
    return SkillResult(summary)


def _wikipedia_summary(topic: str, sentences: int = 2) -> str | None:
    """Fetch a short summary from Wikipedia's REST API (no extra dependency)."""
    try:
        import requests  # noqa: PLC0415 - optional dependency
    except ImportError:
        return None

    session = requests.Session()
    session.headers.update({"User-Agent": "voice-assistant-raghav/1.0"})

    def summary_for(title: str) -> str | None:
        try:
            response = session.get(
                f"https://en.wikipedia.org/api/rest_v1/page/summary/{_quote(title.replace(' ', '_'))}",
                timeout=10,
            )
            if response.status_code != 200:
                return None
            data = response.json()
            if data.get("type", "").endswith("disambiguation"):
                return None
            return (data.get("extract") or "").strip() or None
        except Exception:
            return None

    extract = summary_for(topic)

    if extract is None:
        # Direct title missed — search for the closest article title.
        try:
            search = session.get(
                "https://en.wikipedia.org/w/api.php",
                params={"action": "opensearch", "search": topic, "limit": 1, "format": "json"},
                timeout=10,
            ).json()
            titles = search[1] if len(search) > 1 else []
        except Exception:
            titles = []
        if not titles:
            return None
        extract = summary_for(titles[0])

    if not extract:
        return None

    parts = re.split(r"(?<=[.!?])\s+", extract)
    return " ".join(parts[:sentences]).strip()


def skill_play(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, PLAY_WORDS):
        return None
    query = _strip_words(
        text,
        PLAY_WORDS + ["youtube", "par", "pe", "song", "gaana", "video", "me", "sunao",
                      "suna do", "ka", "ki", "ke", "ek", "koi", "mujhe"],
    )
    if not query:
        webbrowser.open("https://www.youtube.com")
        return SkillResult("YouTube khol raha hoon.")
    webbrowser.open(f"https://www.youtube.com/results?search_query={_quote(query)}")
    return SkillResult(f"YouTube par '{query}' chala raha hoon.")


def skill_weather(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, WEATHER_WORDS):
        return None

    city = _strip_words(
        text,
        WEATHER_WORDS + ["kaisa hai", "kaisa", "batao", "bata do", "aaj ka", "aaj", "ka", "ki", "mein", "me", "in", "how is", "what is"],
    )
    city = city or "Delhi"

    try:
        import requests  # noqa: PLC0415 - optional dependency

        response = requests.get(
            f"https://wttr.in/{_quote(city)}",
            params={"format": "%C|%t|%f|%h|%w"},
            headers={"User-Agent": "curl/8"},
            timeout=10,
        )
        response.raise_for_status()
        parts = response.text.strip().split("|")
        if len(parts) < 5 or "Unknown location" in response.text:
            return SkillResult(f"'{city}' ka mausam nahi mil paya. Sheher ka naam dobara boliye.")
        sky, temp, feels, humidity, wind = parts
        return SkillResult(
            f"{city.title()} mein abhi {sky.strip()} hai, temperature {temp.strip()} "
            f"(feels like {feels.strip()}), humidity {humidity.strip()}, hawa {wind.strip()}."
        )
    except Exception:
        return SkillResult("Mausam ki jaankari abhi nahi mil pa rahi, internet check kar lijiye.")


def skill_note_write(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, NOTE_WORDS):
        return None
    note = _strip_words(text, NOTE_WORDS + ["ki", "ke", "please", "zara"])
    if not note:
        return SkillResult("Kya note karna hai? Boliye: note karo kal 5 baje meeting hai.")
    config.ensure_data_dir()
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with config.notes_file.open("a", encoding="utf-8") as handle:
        handle.write(f"[{stamp}] {note}\n")
    return SkillResult(f"Note kar liya: {note}")


def skill_note_read(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, NOTE_READ_WORDS):
        return None
    if not config.notes_file.exists():
        return SkillResult("Abhi tak koi note nahi hai.")
    lines = [line.strip() for line in config.notes_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        return SkillResult("Abhi tak koi note nahi hai.")
    recent = lines[-5:]
    body = " ... ".join(line.split("] ", 1)[-1] for line in recent)
    return SkillResult(f"Aapke {len(recent)} latest notes: {body}")


def _load_todos(config: Config) -> list[dict]:
    if not config.todo_file.exists():
        return []
    try:
        return json.loads(config.todo_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def _save_todos(config: Config, todos: list[dict]) -> None:
    config.ensure_data_dir()
    config.todo_file.write_text(json.dumps(todos, ensure_ascii=False, indent=2), encoding="utf-8")


def skill_todo_add(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, TODO_ADD_WORDS):
        return None
    task = _strip_words(text, TODO_ADD_WORDS + ["karo", "kar do", "mein", "me", "list", "please"])
    if not task:
        return SkillResult("Kaunsa task add karna hai?")
    todos = _load_todos(config)
    todos.append({"task": task, "created": datetime.now().strftime("%Y-%m-%d %H:%M")})
    _save_todos(config, todos)
    return SkillResult(f"Task add kar diya: {task}. Ab total {len(todos)} task hain.")


def skill_todo_list(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, TODO_LIST_WORDS):
        return None
    todos = _load_todos(config)
    if not todos:
        return SkillResult("Aapki list khaali hai, koi pending task nahi hai.")
    body = ", ".join(f"{i + 1}. {item['task']}" for i, item in enumerate(todos[:10]))
    return SkillResult(f"Aapke {len(todos)} task hain: {body}")


TODO_DONE_PATTERN = re.compile(r"task\s*\d*\s*(done|complete|hatao|hata do|remove)")


def skill_todo_done(text: str, config: Config) -> SkillResult | None:
    # Matches "task done", "task 2 done", "task 3 complete", "kaam ho gaya"...
    if not _has_any(text, TODO_DONE_WORDS) and not TODO_DONE_PATTERN.search(text):
        return None
    todos = _load_todos(config)
    if not todos:
        return SkillResult("List already khaali hai.")

    match = re.search(r"\b(\d+)\b", text)
    if match:
        index = int(match.group(1)) - 1
        if 0 <= index < len(todos):
            done = todos.pop(index)
            _save_todos(config, todos)
            return SkillResult(f"'{done['task']}' complete mark kar diya. {len(todos)} baaki hain.")
        return SkillResult(f"Task number {match.group(1)} exist nahi karta.")

    done = todos.pop(0)
    _save_todos(config, todos)
    return SkillResult(f"'{done['task']}' complete mark kar diya. {len(todos)} baaki hain.")


def skill_calculate(text: str, config: Config) -> SkillResult | None:
    # Needs at least one number, plus either a math keyword or a written operator.
    if not re.search(r"\d", text):
        return None
    if not _has_any(text, CALC_WORDS) and not re.search(r"\d\s*[\+\-\*/x×÷]\s*\d", text):
        return None

    expression = text
    for word, symbol in WORD_MATH.items():
        expression = re.sub(_pattern(word), symbol, expression)
    expression = expression.replace("×", "*").replace("÷", "/")
    expression = re.sub(r"(?<=[\d\s])x(?=[\d\s])", "*", expression)
    expression = re.sub(r"[^0-9\.\+\-\*/%\(\) ]", " ", expression)
    expression = re.sub(r"\s+", "", expression)

    # Bare number, or leftover junk — Claude is better at word problems.
    if not re.search(r"\d\s*[\+\-\*/%]", expression):
        return None

    try:
        result = _safe_eval(expression)
    except Exception:
        return None  # let Claude handle word problems

    pretty = int(result) if float(result).is_integer() else round(result, 4)
    return SkillResult(f"{expression} ka answer hai {pretty}.")


def skill_joke(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, JOKE_WORDS):
        return None
    return SkillResult(random.choice(JOKES))


def skill_screenshot(text: str, config: Config) -> SkillResult | None:
    if not _has_any(text, SCREENSHOT_WORDS):
        return None
    try:
        import pyautogui  # noqa: PLC0415 - optional dependency
    except ImportError:
        return SkillResult("Screenshot ke liye pyautogui install karna padega: pip install pyautogui")

    config.ensure_data_dir()
    path = config.data_dir / f"screenshot-{datetime.now().strftime('%Y%m%d-%H%M%S')}.png"
    try:
        pyautogui.screenshot().save(path)
    except Exception as exc:
        return SkillResult(f"Screenshot nahi le paya: {exc}")
    return SkillResult(f"Screenshot save kar diya: {path}")


# Order matters — the first matching skill wins.
SKILLS: list[Handler] = [
    skill_exit,
    skill_help,
    skill_time,
    skill_date,
    skill_note_read,
    skill_note_write,
    skill_todo_add,
    skill_todo_list,
    skill_todo_done,
    skill_weather,
    skill_open,
    skill_search,
    skill_play,
    skill_screenshot,
    skill_joke,
    skill_calculate,
    skill_greet,
    skill_wikipedia,
]


def handle(text: str, config: Config) -> SkillResult | None:
    """Run the command through every skill; return the first match, else None."""
    normalized = _norm(text)
    for skill in SKILLS:
        result = skill(normalized, config)
        if result is not None:
            return result
    return None
