# 🎙️ Mitra — Raghav ka Voice Assistant

Ek voice assistant jo **aapki awaaz sunta hai**, kaam karta hai, aur jawab deta hai —
Hindi, English, aur Hinglish teeno mein.

Do tarah ke commands samajhta hai:

1. **Built-in skills** — time, website kholna, gaana chalana, mausam, notes, tasks,
   calculation. Ye turant, offline logic se chalte hain (internet sirf web wale
   kaamon ke liye).
2. **Claude brain** — jo command kisi skill se match nahi hoti, uska jawab
   Claude deta hai. Matlab aap kuch bhi poochh sakte hain, aur wo yaad bhi rakhta
   hai ki pehle kya baat hui thi.

---

> **Windows par?** Folder mein `Mitra-chalao.bat` par double-click kar dijiye —
> kuch type karne ki zarurat nahi. Roz ke istemaal ki poori guide:
> [`KAISE-CHALAYEN.md`](KAISE-CHALAYEN.md)

## ⚡ Quick start

```bash
# 1. Code clone karke folder mein aa jaiye
cd voice-assistant-raghav

# 2. Virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Dependencies
pip install -r requirements.txt

# 4. API key set kijiye
cp .env.example .env
#    .env kholiye aur ANTHROPIC_API_KEY= ke aage apni key paste kijiye
#    Key yahan se: https://console.anthropic.com/settings/keys

# 5. Chalaiye
python run.py
```

Ab bas boliye: **"Mitra, aaj ka mausam batao"**

### Bina mic ke test karna ho?

```bash
python run.py --text                    # type karke baat kijiye
python run.py --text --speak            # type kijiye, jawab awaaz mein suniye
python run.py --once "time kya hua"     # ek command chala kar exit
```

`--speak` un machines ke liye hai jinke paas **speaker hain par mic nahi** —
aadha voice experience: likh kar poochhiye, sun kar jawab paiye.

Ye mode tab kaam aata hai jab mic setup mein dikkat ho — pehle text mode se
confirm kar lijiye ki baaki sab theek hai.

---

## 🗣️ Kya-kya keh sakte hain

| Kaam | Aise boliye |
|---|---|
| Time / date | "time kya hua", "aaj ki tarikh batao", "कितने बजे हैं" |
| Website kholna | "youtube kholo", "gmail kholo", "github open karo" |
| App kholna | "calculator kholo", "notepad kholo" |
| Google search | "search karo best laptops", "google karo python tutorial" |
| YouTube | "arijit singh ka gaana chalao", "play tum hi ho" |
| Wikipedia | "albert einstein kaun the", "wikipedia par taj mahal" |
| Mausam | "delhi ka mausam kaisa hai", "aaj barish hogi kya" |
| Note banana | "note karo kal 5 baje meeting hai" |
| Note sunna | "mere notes sunao" |
| Task jodna | "task add karo doodh lana" |
| Task list | "mere kaam batao" |
| Task complete | "task 2 done", "kaam ho gaya" |
| Calculation | "25 into 4 kitna hota hai", "calculate 120 divided by 8" |
| Screenshot | "screenshot lo" (`pip install pyautogui` chahiye) |
| Joke | "ek joke sunao" |
| List of commands | "help", "kya kar sakte ho" |
| Band karna | "bye", "band karo", "exit" |

**Baaki sab kuch** — "python mein file kaise padhte hain", "meri maa ke liye
birthday message likho", "quantum computing simple bhasha mein samjhao" — Claude
handle karta hai.

---

## ⚙️ Settings

Sab kuch `.env` file se control hota hai (poori list `.env.example` mein hai):

| Setting | Matlab |
|---|---|
| `ANTHROPIC_API_KEY` | Claude ki key — iske bina sirf built-in commands chalenge |
| `ASSISTANT_NAME` / `USER_NAME` | Assistant aur aapka naam |
| `WAKE_WORD` | Khaali = har baat ka jawab. `mitra` = "Mitra, ..." bolna padega |
| `RECOGNITION_LANG` | `en-IN` (English + Hinglish) ya `hi-IN` (Devanagari) |
| `ENERGY_THRESHOLD` | Shor wale kamre mein `300`–`4000` set kijiye |
| `TTS_RATE` | Bolne ki speed (default 170) |
| `CLAUDE_EFFORT` | `low` sabse fast — voice ke liye best |

Notes aur tasks yahan save hote hain: `~/.voice-assistant-raghav/`

---

## 🔧 Troubleshooting

**PyAudio install nahi ho raha** (sabse common problem):

```bash
# Windows
pip install pipwin && pipwin install pyaudio

# macOS
brew install portaudio && pip install pyaudio

# Ubuntu / Debian
sudo apt install python3-pyaudio portaudio19-dev
```

**"Input not supported" / "input is not supported" aa raha hai** — matlab jahan
aap chala rahe hain wahan keyboard input allowed nahi hai (online compiler,
Jupyter/Colab cell, ya bina terminal ke run karna). Assistant ab crash nahi karta,
seedha ye rasta batata hai:

```bash
python run.py --once "time kya hua"                    # ek command
python run.py --once "help" --once "mere kaam batao"   # kai commands
printf 'time kya hua\nhelp\n' | python run.py --text   # commands pipe karke
```

Poora voice wala experience (mic + awaaz) sirf apne laptop ke asli terminal par
milega — browser wale Python runners mic aur speaker use nahi kar sakte.

**Mic kaam nahi kar raha** — pehle `python run.py --text` chala kar dekhiye ki
baaki assistant theek hai. Phir OS settings mein microphone permission check
kijiye (macOS: System Settings → Privacy & Security → Microphone).

**Aawaz sunai nahi de rahi (TTS)** — Linux par:
`sudo apt install espeak-ng`. Windows/macOS par built-in voices chal jaati hain.

**Assistant ulta-seedha sun raha hai** — `.env` mein `ENERGY_THRESHOLD=400` set
kijiye, aur mic ke thoda paas boliye. Ya `RECOGNITION_LANG` badal kar dekhiye.

**"API key galat lag rahi hai"** — `.env` mein key ke aas-paas quotes ya extra
space to nahi hai? Key `sk-ant-` se shuru honi chahiye.

---

## 🧪 Tests

```bash
python -m unittest discover -s tests
```

22 tests — command routing, calculator safety, notes/tasks, Wikipedia aur weather
parsing, input/mic fallback, aur Claude brain ka error handling. Na mic chahiye,
na API key, na internet.

---

## 📁 Structure

```
run.py                  # entry point (--text, --once)
assistant/
  config.py             # saari settings + .env loader
  speech.py             # mic se sunna (STT) + bol kar jawab (TTS)
  skills.py             # built-in commands
  brain.py              # Claude API + conversation memory
  app.py                # main loop
tests/test_assistant.py # offline tests
```

Naya command add karna ho? `skills.py` mein ek function likhiye jo `SkillResult`
return kare, aur use `SKILLS` list mein daal dijiye. Bas.
