<h1 align="center">FridgePal</h1>

<p align="center">
  <b>A WhatsApp bot that keeps track of what's in three household fridges. You text it in Hindi, Punjabi, Hinglish or Punglish, the way people actually talk at home.</b>
</p>

<p align="center">
  <a href="https://github.com/ripasso/whatsapp-fridge/actions/workflows/ci.yml"><img src="https://github.com/ripasso/whatsapp-fridge/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/FastAPI-webhook-009688" alt="FastAPI">
  <img src="https://img.shields.io/badge/WhatsApp-Cloud%20API-25d366" alt="WhatsApp Cloud API">
  <img src="https://img.shields.io/badge/LLM-local%20via%20Ollama-000000" alt="Local LLM via Ollama">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT license">
</p>

Built for my mum and auntie, who cook for a large family and lose track of leftovers and ingredients spread across three fridges.

---

## Demo

This is a real run of the bot's message handler against a local model (`gemma4:e4b` on Ollama). The input is a mix of Hinglish and Devanagari, and the replies come back in Hindi:

```text
>> Kitchen fridge mein kal raat ki daal rakhi
✓ रसोई में "daal" जोड़ दिया। (बना हुआ, 0 दिन)

>> Living room fridge mein 12 eggs rakhe
✓ बैठक में "eggs" जोड़ दिया। (कच्चा, 0 दिन)

>> चाची के कमरे वाले फ्रिज में पनीर रख दिया
✓ चाची का कमरा में "paneer" जोड़ दिया। (कच्चा, 0 दिन)

>> Living room fridge se eggs nikaal diye
✓ बैठक से "eggs" हटा दिया।

>> Fridge mein kya hai?
🍲 *फ्रिज में क्या है* 🍲

📍 *रसोई*
🟢 daal — 0 दिन
बैठक अभी खाली है। 🧊

📍 *चाची का कमरा*
🟢 paneer — 0 दिन
```

The model correctly sorted the daal as cooked and the eggs and paneer as raw, and it mapped "living room" to बैठक and "चाची के कमरे" to the Auntie Room fridge.

## The problem

Three fridges, cooked dishes mixed in with raw ingredients, and nobody remembers what went in when. Food gets forgotten and thrown out. Mum and Auntie use WhatsApp all day and don't want another app.

## What it does

- **Understands how the family talks.** Messages are free text in Hindi, Punjabi, Hinglish or Punglish. An LLM extracts the action (add, remove or query), the item, whether it's cooked or raw, and which fridge.
- **Answers in the same language.** Devanagari input gets Hindi replies and Gurmukhi gets Punjabi. Romanised text uses the configured default.
- **Flags food before it goes off.** 🟢 fresh, 🟡 use soon, 🔴 eat today. Cooked food turns 🟡 at 2 days and 🔴 at 4, and raw ingredients at 3 and 5 (configurable).
- **Sends reminders.** At 6 am, 12 pm and 4 pm (Singapore time) it sends every fridge's contents, oldest first.
- **Asks instead of guessing.** If a message doesn't say which fridge, it asks.

## How it works

```mermaid
flowchart LR
    U["WhatsApp message"] --> W["POST /webhook<br/>(FastAPI)"]
    W --> L["Script detection<br/>Devanagari → hi · Gurmukhi → pa"]
    L --> N["LLM intent extraction<br/>→ JSON {action, item, type, fridge}"]
    N --> D[("SQLite<br/>items")]
    D --> R["Reply template<br/>hi / pa / en"]
    R --> S["WhatsApp Cloud API"]
    C["APScheduler<br/>06:00 · 12:00 · 16:00"] --> D
```

| Module | What it does |
|---|---|
| [`main.py`](main.py) | Webhook endpoints and `handle()`, which turns one message into one reply with no WhatsApp I/O, so it can run locally and in CI |
| [`nlp.py`](nlp.py) | Prompts any OpenAI-compatible LLM (local Ollama by default) to return a strict JSON intent |
| [`db.py`](db.py) | SQLite store. Removing an item soft-deletes it, so history is kept |
| [`alerts.py`](alerts.py) | Age and spoilage emoji per item |
| [`i18n.py`](i18n.py) | Hindi, Punjabi and English reply templates |
| [`scheduler.py`](scheduler.py) | Timed reminders |
| [`whatsapp.py`](whatsapp.py) | Sends messages and parses webhook payloads (Meta Cloud API) |

## Engineering decisions

- **An LLM for parsing, templates for replies.** Free-form code-mixed Hindi and Punjabi is impossible to parse with rules, but replies need to be predictable. So the model only produces a small JSON intent, and every reply is a fixed template.
- **Local model by default.** It runs against Ollama, so household messages never leave the house and there are no API costs. Pointing `OPENAI_BASE_URL` at another provider switches it.
- **`handle()` is separate from WhatsApp.** All the logic can be tested without a Meta account or a phone.

## Run locally

```bash
git clone https://github.com/ripasso/whatsapp-fridge.git
cd whatsapp-fridge
pip install -r requirements.txt

ollama pull llama3.2              # or any model; set LLM_MODEL to use another
export WHATSAPP_ACCESS_TOKEN=...  WHATSAPP_PHONE_NUMBER_ID=...  WHATSAPP_VERIFY_TOKEN=...
uvicorn main:app --port 8000
```

Then create a WhatsApp Business app at [developers.facebook.com](https://developers.facebook.com), point its webhook at `https://<your-host>/webhook`, and use your `WHATSAPP_VERIFY_TOKEN`. Put the reminder recipients' numbers under `recipients:` in `config.yaml`.

To try the bot without WhatsApp, call `handle()` directly:

```python
import db, main
db.init_db()
print(main.handle("Kitchen fridge mein daal rakhi", "me", main.load_config()))
```

| Environment variable | Default | Purpose |
|---|---|---|
| `OPENAI_BASE_URL` | `http://localhost:11434/v1` | LLM endpoint (Ollama) |
| `LLM_MODEL` | `llama3.2` | Model name |
| `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_VERIFY_TOKEN` | – | Meta Cloud API credentials |

## Project structure

```
main.py        webhook + message handling
nlp.py         LLM intent extraction
db.py          SQLite storage
alerts.py      spoilage logic
i18n.py        reply templates (hi / pa / en)
scheduler.py   timed reminders
whatsapp.py    WhatsApp Cloud API client
config.yaml    fridges, thresholds, reminder times, recipients
PRD.md         product requirements
```

## License

[MIT](LICENSE)
