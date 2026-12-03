"""FridgePal — WhatsApp fridge tracker for Mum and Auntie."""

import logging
import os
from contextlib import asynccontextmanager
from typing import Any

import yaml
from fastapi import FastAPI, HTTPException, Query, Request

from alerts import summary
from db import add_item, get_all_items, init_db, remove_item
from i18n import LANG, fridge_block
from nlp import extract_intent
from scheduler import start_scheduler, stop_scheduler
from whatsapp import parse_webhook, send_message

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fridgepal")

CONFIG_PATH = os.getenv("CONFIG_PATH", os.path.join(os.path.dirname(__file__), "config.yaml"))
HELP_WORDS = {"help", "madad", "मदद", "ਮਦਦ"}


def load_config() -> dict[str, Any]:
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def detect_lang(text: str, default: str) -> str:
    """Devanagari means Hindi, Gurmukhi means Punjabi; Latin script (Hinglish) falls back to the default."""
    for ch in text:
        if "ऀ" <= ch <= "ॿ":
            return "hi"
        if "਀" <= ch <= "੿":
            return "pa"
    return default


def handle(text: str, sender: str, config: dict[str, Any]) -> str:
    """Turn one incoming message into the reply text. No WhatsApp I/O here, so it can be run locally."""
    lang = detect_lang(text, config.get("default_lang", "hi"))
    t = LANG[lang]
    fridges = {f["id"]: f for f in config["fridges"]}

    if text.strip().lower() in HELP_WORDS:
        return t["help_text"]

    known = sorted({i["name"] for i in get_all_items()})
    intent = extract_intent(text, config["fridges"], known)
    action = intent.get("action")
    item = (intent.get("item") or "").strip()
    fridge = fridges.get(intent.get("fridge") or "")

    if action == "add" and item:
        if not fridge:
            return t["which_fridge"]
        item_type = intent.get("item_type") if intent.get("item_type") in ("cooked", "raw") else "raw"
        add_item(item, item_type, fridge["id"], sender)
        return t["add_confirm"](item, t[item_type], fridge, 0)

    if action == "remove" and item:
        if not fridge:
            return t["which_fridge"]
        if remove_item(item, fridge["id"]):
            return t["remove_confirm"](item, fridge)
        return t["remove_missing"](item, fridge)

    if action == "query":
        items = summary(get_all_items(), config["spoilage"])
        scope = intent.get("query_scope")
        shown = [fridges[scope]] if scope in fridges else list(fridges.values())
        if not items:
            return t["empty_all"]
        blocks = [fridge_block(f, [i for i in items if i["fridge"] == f["id"]], lang) for f in shown]
        return t["summary_header"] + "\n".join(blocks)

    return t["not_found"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = load_config()
    init_db()
    start_scheduler(config)
    logger.info("FridgePal started. Timezone: %s", config["reminders"]["timezone"])
    yield
    stop_scheduler()


app = FastAPI(title="FridgePal", version="0.1.0", lifespan=lifespan)


@app.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(default="", alias="hub.mode"),
    hub_challenge: str = Query(default="", alias="hub.challenge"),
    hub_verify_token: str = Query(default="", alias="hub.verify_token"),
):
    expected = os.getenv("WHATSAPP_VERIFY_TOKEN")
    if expected and hub_mode == "subscribe" and hub_verify_token == expected:
        return int(hub_challenge)
    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def receive_message(request: Request):
    config = load_config()
    for msg in parse_webhook(await request.json()):
        if msg["text"]:
            logger.info("message from %s: %s", msg["from"], msg["text"])
            send_message(msg["from"], handle(msg["text"], msg["from"], config))
    return {"status": "ok"}


@app.get("/health")
async def health():
    return {"status": "ok", "service": "fridgepal"}
