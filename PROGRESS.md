# 📌 Yahan tak pahunche hain — Mitra voice assistant

Ye file isliye hai ki **agli baat-cheet yahin se shuru ho sake**. Naye chat mein
bas ye file khol kar padh lijiye (ya Claude ko bol dijiye "PROGRESS.md padho"),
sab context wapas aa jayega.

*Aakhri update: 16 August 2026*

---

## ✅ Ab tak kya ho chuka hai

1. **Assistant ban gaya** — Hinglish voice assistant, built-in skills + Claude brain
   (branch: `claude/voice-assistant-tasks-6i6sr6`)
2. **"Input not supported" wala error fix ho gaya** — jahan keyboard input support
   nahi hota (online compiler, Colab, bina terminal ke), wahan ab crash nahi hota
   (branch: `claude/input-not-supported-error-rwc3ua`, PR #1)
3. **Raghav ke laptop par chal gaya** — text mode mein, 16 Aug 2026 ko ✅
4. **Saare packages install ho gaye** — `requests`, `anthropic`, `SpeechRecognition`,
   `PyAudio`, `pyttsx3` (Python 3.13 par sab ready-made wheels se, koi compiler nahi laga)
5. **`--speak` option add hua** — Raghav ke paas **mic nahi hai**, par speaker hain.
   Isliye ab text mode mein bhi jawab awaaz mein sunai de sakta hai:
   `python run.py --text --speak` — laptop par test ho gaya, awaaz aa rahi hai ✅
6. **Double-click wali launcher files ban gayin** — `Mitra-chalao.bat` aur
   `Mitra-mic-se-chalao.bat`. Ab PowerShell ki zarurat nahi.
7. **`KAISE-CHALAYEN.md` bani** — roz ke istemaal ki poori guide, commands ki
   list aur troubleshooting ke saath.

## 📋 Aaj ki baat-cheet ka nichod (16 Aug 2026)

Kya-kya hua, order mein:

1. "Input not supported" wala bug fix hua (`assistant/app.py`), 5 naye tests
2. Code laptop par utara — **Git install nahi tha**, isliye ZIP + `Invoke-WebRequest`
   wala rasta apnaya (yahi aage bhi use karna hai)
3. Beech mein ye galtiyan hui thi, aage dhyan rakhna:
   - PowerShell ki jagah Python shell / galat window mein paste karna
   - `C:\Windows\system32` se command chalana (folder mein `cd` karna zaroori)
   - Assistant ke `🧑` prompt par `pip install` likh dena (pehle `bye`)
   - Do lines ek saath paste hone se jud jana (**ek line, ek Enter**)
4. `pip install -r requirements.txt` chal gaya — PyAudio ka Python 3.13 wheel
   maujood hai, koi compiler nahi laga
5. Mic nahi hai ye pata chala → `--speak` option banaya (likhiye, jawab suniye)
6. Claude brain ke liye API key ka step bacha hai (paise ka faisla Raghav ka)

---

## 💻 Laptop par kahan hai (Raghav ka Windows PC)

| Cheez | Detail |
|---|---|
| Folder | `C:\Users\pc\Desktop\mitra\voice-assistant-raghav-claude-input-not-supported-error-rwc3ua` |
| Python | 3.13 (Microsoft Store wala) — chal raha hai ✅ |
| Git | **install nahi hai** — isliye ZIP download karke laaye the |
| Notes/tasks kahan save hote hain | `C:\Users\pc\.voice-assistant-raghav\` |

### Chalane ka tarika

**Roz ke liye:** folder mein `Mitra-chalao.bat` par double-click. Bas.
(Mic aane par: `Mitra-mic-se-chalao.bat`)

PowerShell se:

```powershell
cd $HOME\Desktop\mitra\voice-assistant-raghav-claude-input-not-supported-error-rwc3ua
python run.py --text --speak
```

Roz ke istemaal ki poori guide: **`KAISE-CHALAYEN.md`**

### Naya code laptop par lana ho (git ke bina)

```powershell
cd $HOME\Desktop; Invoke-WebRequest "https://github.com/raghavsuryavanshi554-svg/voice-assistant-raghav/archive/refs/heads/claude/input-not-supported-error-rwc3ua.zip" -OutFile mitra.zip; Expand-Archive mitra.zip -DestinationPath mitra -Force; cd (Get-ChildItem $HOME\Desktop\mitra -Directory)[0].FullName; python run.py --text
```

---

## ☁️ GitHub par kahan hai

- Repo: https://github.com/raghavsuryavanshi554-svg/voice-assistant-raghav
- Sabse nayi branch: `claude/input-not-supported-error-rwc3ua`
- PR #1: https://github.com/raghavsuryavanshi554-svg/voice-assistant-raghav/pull/1 (khula hua hai)
- Repo mein abhi `main` branch nahi hai — code sirf in do branches par hai

---

## 🔜 Agla kaam (jo abhi baaki hai)

Priority ke hisaab se:

### 1. ~~Packages install~~ — HO GAYA ✅

### 2. Claude brain chalu karna (khule sawaalon ke jawab ke liye)

`anthropic` package lag chuka hai, ab sirf key baaki hai —
https://console.anthropic.com/settings/keys se lekar (dhyan: Claude Pro
subscription se alag cheez hai, ismein apne credits daalne padte hain):
```powershell
copy .env.example .env
notepad .env        # ANTHROPIC_API_KEY= ke aage key paste karke save
```

### 3. Mic ka intezaam (ruka hua — hardware chahiye)

Raghav ke paas abhi **mic nahi hai**. Software poori tarah taiyar hai —
jis din koi bhi mic lagega (earphone wala mic, USB mic, ya webcam),
`python run.py` seedha chal jayega, kuch install nahi karna padega.

Tab tak: `python run.py --text --speak` — likhiye, aur jawab awaaz mein suniye.

### 4. Ho sake to
- Git install karna (https://git-scm.com/downloads) — phir ZIP ki zarurat nahi
- `main` branch banana aur PR #1 merge karna
- Naye skills add karna (`assistant/skills.py` mein)

---

## 🧠 Naye chat mein ye paste kar dijiye

> Mera voice assistant project hai `raghavsuryavanshi554-svg/voice-assistant-raghav`,
> branch `claude/input-not-supported-error-rwc3ua`. `PROGRESS.md` padh lo — usmein
> likha hai kahan tak pahunche hain aur aage kya karna hai. Main Windows par hoon,
> Python 3.13 hai, Git nahi hai. Hinglish mein baat kijiye.

---

## 🗂️ Code kahan kya hai

```
Mitra-chalao.bat        # double-click karke chalaiye (text + awaaz)
Mitra-mic-se-chalao.bat # double-click, mic wala mode
KAISE-CHALAYEN.md       # roz ke istemaal ki guide
run.py                  # entry point — --text, --speak, --once
assistant/
  config.py             # settings + .env loader
  speech.py             # mic (STT) + awaaz (TTS)
  skills.py             # built-in commands (time, notes, tasks, weather...)
  brain.py              # Claude API + memory
  app.py                # main loop + input/mic fallback (yahin wala fix tha)
tests/test_assistant.py # 24 offline tests
```

Tests chalane ke liye: `python -m unittest discover -s tests`

---

## 🐛 Jo dikkatein aayi thi aur unka hal

| Dikkat | Hal |
|---|---|
| "input not supported" | Code mein fix ho gaya — ab saaf message deta hai, crash nahi karta |
| `git : not recognized` | Git install nahi hai — ZIP download wala tarika use kiya |
| `cd` se path nahi mila | `C:\Windows\system32` mein the, Desktop par jaana tha |
| Do lines jud gayin | PowerShell mein ek baar mein ek hi line paste kijiye |
| `pip install -r requirements.txt` | Python 3.13 par bina dikkat chal gaya — PyAudio ka ready-made wheel maujood hai |
| Assistant ke andar pip command daal di | `🧑` = assistant, `PS C:\...>` = PowerShell. Pehle `bye` likhiye |
