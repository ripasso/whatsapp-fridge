# FridgePal

A WhatsApp bot that helps track what is in three fridges across a household. Built for my mum and auntie, who cook for a large family and manage ingredients, leftovers, and cooked dishes across multiple fridges.

The bot understands Hindi, Punjabi, Hinglish, and Punglish because that is how people actually talk at home. It sends reminders three times a day so nothing gets forgotten and nothing goes bad.

## What it tracks

- Cooked dishes: what was made, when it was made, which fridge it is in
- Raw ingredients: vegetables, dairy, meats, pantry items
- Spoilage: each item has a category-based expiry window, and the bot flags things that are close to going off

## Spoilage rules

- Cooked food: yellow after 2 days, red after 4 days
- Dairy: yellow after 2 days, red after 4 days
- Vegetables: yellow after 3 days, red after 5 days

## Daily reminders (SGT)

- 6:00 AM: full inventory of all three fridges
- 12:00 PM: lunch nudge, cooked dishes only, oldest first
- 4:00 PM: evening check, what needs to be used tonight

## How it works

1. Mum or Auntie texts the bot in Hindi, Punjabi, or mixed language
2. The bot parses the message, identifies items, quantities, and which fridge they went into or came from
3. It updates the inventory and confirms back in the same language
4. Scheduled reminders send summaries at set times

## Setup

1. Create a WhatsApp Business app at https://developers.facebook.com
2. Get a phone number through the Meta Business platform
3. Set up the webhook to point to your deployed server
4. Configure environment variables for Meta's API keys

## Project structure

```
src/
  bot/              # WhatsApp webhook handler and message router
  nlp/              # Language parsing for Hindi, Punjabi, Hinglish, Punglish
  inventory/        # Fridge inventory management and spoilage tracking
  scheduler/        # Daily reminder jobs
requirements.txt
PRD.md
```
