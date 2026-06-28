"""Spoilage detection and alert logic."""

from datetime import datetime, timezone
from typing import Any


def _age_days(added_at: str) -> int:
    added = datetime.fromisoformat(added_at)
    now = datetime.now(timezone.utc)
    return (now - added).days


def spoilage_emoji(age_days: int, cooked: bool, thresholds: dict) -> str:
    if cooked:
        if age_days >= thresholds["cooked_days_critical"]:
            return "🔴"
        if age_days >= thresholds["cooked_days_warn"]:
            return "🟡"
        return "🟢"
    if age_days >= thresholds["raw_meat_days"]:
        return "🔴"
    if age_days >= thresholds["raw_dairy_days"]:
        return "🟡"
    if age_days < thresholds["raw_default_days"]:
        return "🟢"
    return "🟡"


def flagged(items: list[dict[str, Any]], thresholds: dict) -> list[dict[str, Any]]:
    flagged_items = []
    for item in items:
        if item.get("removed_at"):
            continue
        age = _age_days(item["added_at"])
        cooked = item["item_type"] == "cooked"
        emoji = spoilage_emoji(age, cooked, thresholds)
        if emoji in ("🟡", "🔴"):
            flagged_items.append({**item, "age_days": age, "emoji": emoji})
    return flagged_items


def summary(items: list[dict[str, Any]], thresholds: dict) -> list[dict[str, Any]]:
    return [
        {
            **item,
            "age_days": _age_days(item["added_at"]),
            "emoji": spoilage_emoji(
                _age_days(item["added_at"]),
                item["item_type"] == "cooked",
                thresholds,
            ),
        }
        for item in items
        if not item.get("removed_at")
    ]
