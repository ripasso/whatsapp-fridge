"""NLP — extract structured intent from free-text Hindi/Punjabi messages using an LLM."""

import json
import os
from openai import OpenAI

API_BASE = os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1")
API_KEY = os.getenv("OPENAI_API_KEY", "ollama")
MODEL = os.getenv("LLM_MODEL", "llama3.2")

client = OpenAI(base_url=API_BASE, api_key=API_KEY)

def extract_intent(message: str, fridges: list[dict], known_items: list[str]) -> dict:
    fridge_names = ", ".join(f["name"] for f in fridges)
    fridge_ids = ", ".join(f["id"] for f in fridges)
    items = ", ".join(known_items) if known_items else "any food item"

    prompt = f"""You are an assistant for a fridge-tracking app called FridgePal. The user sends a WhatsApp message in Hindi or Punjabi (or Hinglish/Punglish) to add something, remove something, or ask what's in the fridge.

The available fridges are:
{fridge_names} (ids: {fridge_ids})

Known items so far: {items}

Your job: extract a JSON object with these fields:
- action: "add" | "remove" | "query"
- item: the food item mentioned (string), null if action is "query"
- item_type: "cooked" | "raw", null if unclear or action is "query"
- fridge: fridge id, null if not specified or action is "query_all"
- query_scope: null | "all" | "<fridge_id>" — only for action="query"

Rules:
- If the message mentions adding something (rakhna, daal, add, put, etc.) → action "add"
- If the message mentions removing something (nikaalna, khatam, finish, remove, etc.) → action "remove"
- If the message asks what's in the fridge (kya hai, batao, show, list, etc.) → action "query", query_scope "all" or specific fridge
- Cooked dishes: daal, sabzi, roti, paratha, chicken, paneer dish, curry, rice, chole, rajma, kadhi, kheer, etc.
- Raw ingredients: eggs, milk, dahi, vegetables, raw meat, paneer (uncooked), atta, onions, tomatoes, etc.
- Map fridge mentions to IDs: kitchen / rasoi → kitchen, living room / baithak → living_room, auntie room / chachi → auntie_room

Return ONLY valid JSON, no other text.
Message: {message}"""

    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        raw = resp.choices[0].message.content.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
            if raw.endswith("```"):
                raw = raw[:-3]
        return json.loads(raw)
    except Exception as e:
        print(f"NLP error: {e}")
        return {"action": "unknown", "error": str(e)}
