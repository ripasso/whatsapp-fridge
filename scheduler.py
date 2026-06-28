"""Scheduler — sends automated fridge reminders at configured times via APScheduler."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
from typing import Any

from db import get_all_items, get_fridge_items
from alerts import spoilage_alert
from i18n import reminder_for_lang
from whatsapp import send_message

_scheduler: BackgroundScheduler | None = None


def _build_summary(fridge: dict[str, Any], items: list[dict[str, Any]], lang: str) -> str:
    fridge_items = []
    for item in items:
        alert_level = spoilage_alert(item)
        fridge_items.append({
            "name": item["name"],
            "type": item["item_type"],
            "days": item["age_days"],
            "alert": alert_level,
        })
    return reminder_for_lang(fridge, fridge_items, lang)


def _send_reminders(config: dict[str, Any]) -> None:
    fridges = config["fridges"]
    langs = config.get("languages", ["hi"])
    default_numbers = config.get("default_numbers", [])

    if not default_numbers:
        return

    all_items = get_all_items()
    for phone in default_numbers:
        for lang in langs:
            blocks = []
            for fridge in fridges:
                fid = fridge["id"]
                items = [i for i in all_items if i["fridge"] == fid]
                blocks.append(_build_summary(fridge, items, lang))
            
            full_msg = "\n\n".join(blocks)
            timestamp = datetime.now(pytz.timezone(config.get("timezone", "Asia/Singapore"))).strftime("%I:%M %p SGT")
            header = f"📋 {timestamp}\n{full_msg}"
            send_message(phone, header)


def start_scheduler(config: dict[str, Any]) -> BackgroundScheduler:
    global _scheduler
    tz = pytz.timezone(config.get("timezone", "Asia/Singapore"))
    _scheduler = BackgroundScheduler(timezone=tz)
    
    reminder_times = config.get("reminders", {}).get("times", ["06:00", "12:00", "16:00"])
    for time_str in reminder_times:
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
