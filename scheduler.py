"""Scheduler — sends automated fridge reminders at configured times via APScheduler."""

from datetime import datetime
from typing import Any

import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from alerts import summary
from db import get_all_items
from i18n import LANG, fridge_block
from whatsapp import send_message

_scheduler: BackgroundScheduler | None = None


def build_reminder(config: dict[str, Any], lang: str) -> str:
    """Every fridge's contents, oldest first, with a timestamped header."""
    tz = pytz.timezone(config["reminders"]["timezone"])
    items = summary(get_all_items(), config["spoilage"])
    blocks = [fridge_block(f, [i for i in items if i["fridge"] == f["id"]], lang) for f in config["fridges"]]
    stamp = datetime.now(tz).strftime("%I:%M %p")
    return f"📋 {stamp}\n{LANG[lang]['reminder_header']}" + "\n".join(blocks)


def _send_reminders(config: dict[str, Any]) -> None:
    lang = config.get("default_lang", "hi")
    for phone in config.get("recipients") or []:
        send_message(str(phone), build_reminder(config, lang))


def start_scheduler(config: dict[str, Any]) -> None:
    global _scheduler
    tz = pytz.timezone(config["reminders"]["timezone"])
    _scheduler = BackgroundScheduler(timezone=tz)
    for time_str in config["reminders"]["times"]:
        hour, minute = map(int, time_str.split(":"))
        _scheduler.add_job(
            _send_reminders,
            CronTrigger(hour=hour, minute=minute, timezone=tz),
            args=[config],
            id=f"reminder_{time_str}",
            replace_existing=True,
        )
    _scheduler.start()


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None
