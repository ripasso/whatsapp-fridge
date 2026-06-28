# FridgePal — PRD

## Vision

A WhatsApp bot that helps Mum and Auntie know exactly what's in their three fridges, what needs eating soon, and what's still raw — all in Punjabi and Hindi, no new apps to learn.

## Problem

Three fridges across the house. Cooked dishes mixed in with raw ingredients. Nobody remembers what went in when. Food gets forgotten, goes bad, gets thrown out. Mum and Auntie use WhatsApp constantly — they don't want another app.

## Users

- **Mum** — primary user, speaks Punjabi and Hindi, uses WhatsApp daily
- **Auntie** — secondary user, same language profile, has a fridge in her room
- Both are non-technical. Zero tolerance for confusing interfaces.

## How It Works

They message the FridgePal WhatsApp number exactly like they'd text family:

> "Kitchen fridge mein kal raat ki daal rakhi" *(Put last night's daal in the kitchen fridge)*

> "Fridge mein kya hai?" *(What's in the fridges?)*

> "Living room fridge se eggs nikaal diye" *(Took eggs out of the living room fridge)*

The bot understands natural Hindi/Punjabi, knows which fridge they mean, categorises items, tracks time, and warns about old food.

## MVP Features

### 1. Add Items
- Via WhatsApp message: say what, which fridge, and optionally when
- Auto-detects item type: cooked dish vs raw ingredient
- Auto-records timestamp
- Examples: "Kitchen fridge mein aaj subah ka paneer rakha" → cooked dish, kitchen, timestamped now

### 2. Check Fridge Contents
- Message: "Fridge mein kya hai?" or "Kitchen fridge dikhao"
- Returns a list grouped by fridge, sorted by age (oldest first)
- Each item shows: name, type (cooked/raw), how many days it's been there
- Items approaching spoilage are flagged ⚠️

### 3. Remove Items
- Message: "Daal khatam ho gayi" or "Kitchen fridge se daal nikaal di"
- Removes the item from tracking
- Confirms with a quick reply

### 4. Spoilage Alerts
- On every "what's in the fridge" query, oldest items appear first
- Cooked dishes flagged after 3 days, raw ingredients flagged based on type (meat: 2 days, vegetables: 5 days, dairy: 4 days)
- Warning emoji system: 🟢 fresh → 🟡 use soon → 🔴 eat today or toss

### 5. Three Fridge Support
- Auntie's room fridge
- Living room fridge
- Kitchen fridge
- Each item tagged with its location
- Can query all fridges at once or a specific one

### 6. Punjabi + Hindi
- All responses in the language the user messaged in
- Natural conversational tone — like family texting, not a robot
- Code-switching (Hinglish/Punglish) handled gracefully

### 7. Item Type Auto-Detection
- **Cooked dish**: daal, sabzi, roti, chicken curry, rice, paratha, etc.
- **Raw ingredient**: eggs, milk, vegetables, raw meat, paneer (uncooked), atta, etc.
- Manual override: user can specify "cooked" or "raw" in the message

### 8. Automated Fridge Reminders
Daily WhatsApp messages at three key times so Mum and Auntie always know what's in their fridges without having to ask:

- **6:00 AM SGT** — Morning briefing. Full fridge summary: what's in each of the 3 fridges, oldest items first, any items flagged for immediate use (🔴).
- **12:00 PM SGT** — Lunch nudge. Lists only cooked dishes across all fridges, sorted by age. Helps decide what to heat up or finish.
- **4:00 PM SGT** — Evening check. Complete fridge snapshot again. Highlights items added in the last 24 hours and any yellow/red warnings.

Each reminder is a single WhatsApp message. Example:

> ☀️ **Savera fridge update — Sunday, 6:00 AM SGT**
>
> 🟡 **Auntie's room fridge:**
> • Chawal (cooked) — 2 din
> • Paneer (raw) — 1 din
>
> 🟢 **Living room fridge:**
> • Rajma (cooked) — today
> • Anda (raw) — 1 din
>
> 🔴 **Kitchen fridge:**
> • Chicken curry (cooked) — 4 din ⚠️ jaldi use karo
> • Palak (raw) — 3 din
>
> 3 cheezein aaj khatam karni chahiye

**Implementation:** Backend scheduler (APScheduler or Celery Beat) triggers 3 daily jobs per registered WhatsApp number. Each job queries the database for that household's fridges, formats the message in the user's preferred language, and sends via WhatsApp Cloud API.

**Opt-out:** Users can reply "reminders band karo" to stop, "reminders shuru karo" to resume.

## Explicitly Out of Scope (MVP)

- Photos of fridge contents
- Barcode scanning
- Recipe suggestions based on available ingredients
- Shopping list generation
- Expiry date tracking (just tracks days-in-fridge)
- Multiple households
- Voice messages (text only)
- Web dashboard or mobile app
- User accounts / login (just the WhatsApp number)

## WhatsApp Integration

Uses WhatsApp Business Cloud API (via Meta):

- A dedicated WhatsApp Business number
- Webhook receives incoming messages
- Backend processes natural language, queries database, sends reply
- No app install required — just save the number as a contact

### Message Flow

```
User: "Kitchen fridge mein sabzi rakhi"
  → Bot detects: add action, kitchen fridge, item "sabzi", type=cooked
  → Stores in DB with timestamp
  → Replies: "✓ Kitchen fridge mein sabzi add ho gayi. 0 din."

User: "Fridge mein kya hai?"
  → Bot queries all fridges, sorts by age desc
  → Replies:
    "🟡 Kitchen fridge (3 items):
       • Sabzi — 3 din (cooked) ⚠️ jaldi use karo
       • Eggs — 1 din (raw)
       • Dahi — 1 din (raw)
     🟢 Living room (1 item):
       • Roti — 1 din (cooked)
     🟢 Auntie room (empty)"
```

## Technical Architecture

### Stack

| Layer | Choice | Why |
|-------|--------|-----|
| Backend | FastAPI (Python) | Lightweight, async, well-suited for webhooks |
| WhatsApp API | Meta WhatsApp Cloud API | Official, free tier available |
| Database | SQLite | Zero setup, enough for household use |
| NLP | LLM-based intent extraction | Natural Hindi/Punjabi → structured data |
| Hosting | Zo user service | Runs 24/7, always reachable |

### Project Structure

```
whatsapp-fridge/
├── app/
│   ├── main.py              # FastAPI server + webhook endpoint
│   ├── whatsapp.py          # WhatsApp message send/receive
│   ├── nlp.py               # Intent + entity extraction from Hindi/Punjabi
│   ├── fridge.py            # Fridge/item CRUD logic
│   ├── alerts.py            # Spoilage detection and sorting
│   └── i18n.py              # Hindi + Punjabi response templates
├── db/
│   └── schema.sql           # Database schema
├── config.yaml              # Fridge names, spoilage thresholds, language settings
├── requirements.txt
├── README.md
└── PRD.md
```

### Database Schema

```sql
CREATE TABLE items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  name_hi TEXT,              -- Hindi name
  name_pa TEXT,              -- Punjabi name
  item_type TEXT NOT NULL,   -- 'cooked' or 'raw'
  fridge TEXT NOT NULL,      -- 'kitchen', 'living_room', 'auntie_room'
  added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  added_by TEXT,             -- WhatsApp number of who added it
  removed_at TIMESTAMP,      -- NULL if still in fridge
  notes TEXT
);
```

## Config

```yaml
fridges:
  - id: kitchen
    name: "Kitchen"
    name_hi: "रसोई"
    name_pa: "ਰਸੋਈ"
  - id: living_room
    name: "Living Room"
    name_hi: "बैठक"
    name_pa: "ਬੈਠਕ"
  - id: auntie_room
    name: "Auntie Room"
    name_hi: "चाची का कमरा"
    name_pa: "ਚਾਚੀ ਦਾ ਕਮਰਾ"

spoilage:
  cooked_days_warn: 2
  cooked_days_critical: 4
  raw_dairy_days: 4
  raw_meat_days: 2
  raw_veg_days: 5
  raw_default_days: 4

reminders:
  timezone: Asia/Singapore
  times:
    - "06:00"
    - "12:00"
    - "16:00"

languages:
  - hi
  - pa
```

## NLP Approach

Rather than building a full NLU pipeline, the system uses an LLM (via API) to extract structured intent from free-text Hindi/Punjabi messages.

Input: `"Kitchen wale fridge mein aaj subah banaye hue chole rakhe"`
Output:
```json
{
  "action": "add",
  "item": "chole",
  "item_type": "cooked",
  "fridge": "kitchen",
  "timestamp": "today morning"
}
```

The LLM prompt includes the full list of known items, fridges, and categories to ensure accurate mapping.

## Success Criteria

- Mum/Auntie can add an item in under 10 seconds via WhatsApp
- "What's in the fridge" query returns results in under 2 seconds
- Spoilage warnings correctly flag items older than thresholds
- Works entirely in Hindi and Punjabi without English fallback
- Zero confusion between the three fridges
