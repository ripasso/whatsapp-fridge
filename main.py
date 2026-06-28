"""FridgePal — WhatsApp fridge tracker for Mum and Auntie."""

import json
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any

import yaml
from fastapi import FastAPI, Request, Query, HTTPException

from db import init_db, add_item, remove_item, get_all_items, get_fridge_items, get_item_stats
from nlp import extract_intent
from whatsapp import send_message, parse_webhook
from i18n import LANG, reminder_for_lang
from alerts import spoilage_alert
from scheduler import start_scheduler, stop_scheduler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fridgepal")

CONFIG_PATH = os.getenv("CONFIG_PATH", os.path.join(os.path.dirname(__file__), "config.yaml"))


def load_config() -> dict[str, Any]:
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = load_config()
    app.state.config = config
    init_db()
    start_scheduler(config)
    logger.info(f"🧊 FridgePal started. Timezone: {config.get('timezone', 'Asia/Singapore')}")
    yield
    stop_scheduler()
    logger.info("FridgePal shut down.")


app = FastAPI(title="FridgePal", version="0.1.0", lifespan=lifespan)


def _detect_lang(text: str, config: dict[str, Any]) -> str:
    """Naive language detection: check for Devanagari vs Gurmukhi script ranges."""
    for ch in text:
        cp = ord(ch)
        if 0x0900 <= cp <= 0x097F:
            return "hi"
        if 0x0A00 <= cp <= 0x0A7F:
            return "pa"
    return config.get("default_lang", "hi")


def _fridge_name(fridge_id: str, lang: str, config: dict[str, Any]) -> dict[str, str]:
    for f in config["fridges"]:
        if f["id"] == fridge_id:
            return f
    return {"name": fridge_id, "name_hi": fridge_id, "name_pa": fridge_id}


async def _process_message(body: dict[str, Any]) -> None:
    config = load_config()
    parsed = parse_webhook(body)
    if not parsed:
        return

    phone = parsed["from"]
    text = parsed["text"]
    lang = _detect_lang(text, config)
    fridge_names = {f["id"]: f for f in config["fridges"]}

    logger.info(f"📩 {phone} [{lang}]: {text}")

    # --- Intent extraction ---
    intent = extract_intent(text, fridge_names)
    action = intent.get("action")
    item_name = intent.get("item", "").strip()
    fridge_id = intent.get("fridge", "")
    item_type = intent.get("item_type", "raw")

    if action == "add" and item_name:
        if fridge_id not in fridge_names:
            send_message(phone, LANG[lang]["unknown_fridge"](fridge_id))
            return
        add_item(item_name, fridge_id, item_type, phone)
        fridge = fridge_names[fridge_id]
        send_message(phone, LANG[lang]["add_confirm"](item_name, item_type, fridge, 0))
        return

    if action == "remove" and item_name:
        removed = remove_item(item_name, fridge_id)
        if removed:
            send_message(phone, LANG[lang]["remove_confirm"](item_name))
        else:
            send_message(phone, LANG[lang]["not_found"](item_name))
        return

    if action == "query":
        items = get_fridge_items(fridge_id) if fridge_id else get_all_items()
        if not items:
            fridge = fridge_names.get(fridge_id)
            send_message(phone, LANG[lang]["empty_fridge"](fridge if fridge_id else None))
            return

        for item in items:
            item["alert"] = spoilage_alert(item)

        if fridge_id:
            fridge = fridge_names[fridge_id]
            text = reminder_for_lang(fridge, items, lang)
        else:
            blocks = []
            for fid, finfo in fridge_names.items():
                fitems = [i for i in items if i["fridge"] == fid]
                if fitems:
                    blocks.append(reminder_for_lang(finfo, fitems, lang))
            if not blocks:
                send_message(phone, LANG[lang]["empty_all"]())
                return
            text = "\n\n".join(blocks)

        send_message(phone, text)
        return

    if action == "stats":
        stats = get_item_stats()
        lines = [LANG[lang]["stats_header"]()]
        for fid, finfo in fridge_names.items():
            s = stats.get(fid, {})
            lines.append(LANG[lang]["stats_row"](finfo, s.get("total", 0), s.get("cooked", 0), s.get("raw", 0)))
        lines.append(LANG[lang]["stats_footer"](sum(v["total"] for v in stats.values())))
        send_message(phone, "\n".join(lines))
        return

    # Fallback
    send_message(phone, LANG[lang]["confused"]())


@app.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(default="", alias="hub.mode"),
    hub_challenge: str = Query(default="", alias="hub.challenge"),
    hub_verify_token: str = Query(default="", alias="hub.verify_token"),
):
    config = load_config()
    verify_token = config.get("whatsapp", {}).get("verify_token", "fridgepal_secret")
    if hub_mode == "subscribe" and hub_verify_token == verify_token:
        return int(hub_challenge)
    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def receive_message(request: Request):
    body = await request.json()
    await _process_message(body)
    return {"status": "ok"}


@app.get("/health")
async def health():
    return {"status": "ok", "service": "fridgepal"}
