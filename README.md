# FridgePal 🧊

WhatsApp bot that helps Mum and Auntie track what's in their three fridges. Knows what's cooked, what's raw, what's about to go bad. Understands Hindi, Punjabi, and Hinglish/Punglish. Sends automated reminders at 6am, 12pm, and 4pm SGT.

## How it works

Mum texts the bot in Hindi or Punjabi:
- "Kitchen fridge mein chole rakhe" → adds cooked chole to kitchen fridge
- "Fridge mein kya hai?" → lists all 3 fridges with spoilage warnings
- "Living room se anda nikaal diya" → removes eggs from living room fridge

The bot auto-detects cooked vs raw, tracks age by days, and flags items with 🟢🟡🔴 emojis so nothing goes bad unnoticed.

## Project structure

```
whatsapp-fridge/
├── main.py          FastAPI server + webhook handler
├── whatsapp.py      WhatsApp Cloud API integration
├── nlp.py           LLM-based intent extraction from Hindi/Punjabi
├── db.py            SQLite storage for fridge items
├── alerts.py        Spoilage detection logic
├── i18n.py          Hindi, Punjabi, English message templates
├── scheduler.py     Automated reminders (6am, 12pm, 4pm SGT)
├── config.yaml      Fridge names, spoilage rules, reminder schedule
├── requirements.txt
├── PRD.md
└── README.md
```

## Setup

1. Create a WhatsApp Business app at https://developers.facebook.com
2. Get a phone number ID and a permanent access token
3. Set environment variables:

```bash
export WHATSAPP_TOKEN="your-access-token"
export WHATSAPP_PHONE_ID="your-phone-number-id"
export OPENAI_API_KEY="sk-..."        # or compatible API
export OPENAI_BASE_URL="https://..."  # optional, defaults to OpenAI
export WHATSAPP_VERIFY_TOKEN="any-secret-string"
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Run the server:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

6. Configure the WhatsApp webhook to point at `https://your-server.com/webhook`
7. Save Mum and Auntie's WhatsApp numbers — they text the bot and it just works.

## Config

Edit `config.yaml` to rename fridges, adjust spoilage thresholds, or change reminder times. By default:

- Cooked dishes: 🟡 after 2 days, 🔴 after 4 days
- Raw meat: 🟡 after 1 day, 🔴 after 2 days
- Dairy: 🟡 after 2 days, 🔴 after 4 days
- Vegetables: 🟡 after 3 days, 🔴 after 5 days

## Reminders

Three times daily (SGT):
- 6:00 AM — Full fridge inventory across all 3 fridges
- 12:00 PM — Lunch nudge: cooked dishes only, oldest first
- 4:00 PM — Evening check: what needs using tonight
