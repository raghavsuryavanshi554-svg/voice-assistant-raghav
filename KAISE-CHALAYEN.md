# 🚀 Mitra ko kaise chalayein — Raghav ke liye

Ye file roz kaam aayegi. Kuch yaad rakhne ki zarurat nahi — bas yahan dekh lijiye.

---

## Sabse aasan tarika (roz ke liye yahi)

Apne folder mein jaiye:

```
C:\Users\pc\Desktop\mitra\voice-assistant-raghav-claude-input-not-supported-error-rwc3ua
```

Usmein **`Mitra-chalao.bat`** file par **double-click** kijiye.

Bas. Ek kaali window khulegi aur Mitra chalu ho jayega:

```
============================================================
  Mitra — Raghav ka voice assistant  [TEXT MODE]
============================================================
🤖 Namaste Raghav! Mai Mitra hoon. Boliye, kya kaam hai?
🧑
```

`🧑` ke aage apna sawaal likhiye aur **Enter** dabaiye. Jawab screen par bhi
aayega aur **awaaz mein bhi** sunai dega.

Band karne ke liye likhiye: **`bye`**

> 💡 **Desktop par shortcut bana lijiye** — `Mitra-chalao.bat` par right-click →
> **Send to** → **Desktop (create shortcut)**. Phir Desktop se hi double-click
> kar sakte hain, folder kholne ki zarurat nahi.

---

## Mic aa jaye to

Jis din earphone/mic lagega, us din **`Mitra-mic-se-chalao.bat`** par double-click
kijiye — phir type karne ki zarurat nahi, bol kar baat kar sakte hain.

Software poori tarah taiyar hai, kuch install nahi karna padega.

---

## PowerShell se chalana ho to

```powershell
cd $HOME\Desktop\mitra\voice-assistant-raghav-claude-input-not-supported-error-rwc3ua
python run.py --text --speak
```

| Command | Kya karta hai |
|---|---|
| `python run.py --text --speak` | Type kijiye, jawab awaaz mein (**roz wala**) |
| `python run.py --text` | Type kijiye, jawab sirf screen par (chup-chaap) |
| `python run.py` | Mic se bol kar baat (mic chahiye) |
| `python run.py --once "time kya hua"` | Ek command chala kar turant band |

---

## Kya-kya bol/likh sakte hain

| Kaam | Aise likhiye |
|---|---|
| ⏰ Time / date | `time kya hua` · `aaj ki tarikh batao` |
| 🌐 Website | `youtube kholo` · `gmail kholo` · `github open karo` |
| 🖥️ App | `calculator kholo` · `notepad kholo` |
| 🔍 Search | `search karo best laptops` |
| 🎵 Gaana | `arijit singh ka gaana chalao` |
| 📖 Wikipedia | `albert einstein kaun the` |
| 🌤️ Mausam | `delhi ka mausam kaisa hai` |
| 📝 Note banana | `note karo kal 5 baje meeting hai` |
| 📖 Note sunna | `mere notes sunao` |
| ✅ Task jodna | `task add karo doodh lana` |
| 📋 Task list | `mere kaam batao` |
| ✔️ Task pura | `task 2 done` |
| 🔢 Calculation | `25 into 4 kitna hota hai` |
| 😄 Joke | `ek joke sunao` |
| ❓ Sab kuch | `help` |
| 👋 Band karna | `bye` |

**Baaki har sawaal** (jaise "maa ke liye birthday message likho") Claude jawab
dega — par uske liye API key chahiye, wo abhi nahi lagi hai.

Aapke notes aur tasks yahan save rehte hain, band karne par bhi nahi mitte:
`C:\Users\pc\.voice-assistant-raghav\`

---

## Kuch gadbad ho jaye to

| Problem | Kya kijiye |
|---|---|
| Window khulte hi band ho jati hai | `Mitra-chalao.bat` ka use kijiye (usmein `pause` hai, error dikhega) |
| `python : term not recognized` | Python installer chalaiye → **Modify** → "Add Python to PATH" tick |
| Awaaz nahi aa rahi | Speaker/volume check kijiye; ya `python run.py --text` se sirf text mode chalaiye |
| `input not supported` | Aap online compiler par chala rahe hain — apne laptop ke folder se chalaiye |
| Folder hi nahi mil raha | Neeche "Naya code download" wali line chala dijiye |
| Kuch aur | Error ka screenshot leke Claude ko dikha dijiye |

---

## Naya code download karna ho (git ke bina)

PowerShell mein ye ek line:

```powershell
cd $HOME\Desktop; Invoke-WebRequest "https://github.com/raghavsuryavanshi554-svg/voice-assistant-raghav/archive/refs/heads/claude/input-not-supported-error-rwc3ua.zip" -OutFile mitra.zip; Expand-Archive mitra.zip -DestinationPath mitra -Force; cd (Get-ChildItem $HOME\Desktop\mitra -Directory)[0].FullName; dir
```

---

## Claude brain chalu karna ho (khule sawaalon ke liye)

1. https://console.anthropic.com/settings/keys par account banaiye
2. Billing mein credits daaliye (minimum $5 — Claude Pro se **alag** cheez hai)
3. Key copy kijiye
4. Folder mein `.env.example` ko copy karke `.env` banaiye, usmein
   `ANTHROPIC_API_KEY=` ke aage key paste karke save kijiye
5. Mitra dobara chalaiye — peeli warning gayab, brain chalu ✅

Kharcha lagbhag ₹0.50–₹1 per sawaal. Sasta chahiye to `.env` mein
`CLAUDE_MODEL=claude-haiku-4-5` kar dijiye.

---

## Poori kahani kahan likhi hai

`PROGRESS.md` — usmein ye likha hai ki ab tak kya-kya hua, kya baaki hai, aur
naye chat mein Claude ko kya bolna hai.
