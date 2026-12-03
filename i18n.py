"""Templates for WhatsApp messages in Hindi, Punjabi, and English."""

from typing import Any, Callable

Template = Callable[..., str]

HI: dict[str, Template] = {
    "add_confirm": lambda item, item_type_label, fridge, days: (
        f"✓ {fridge['name_hi']} में \"{item}\" जोड़ दिया। ({item_type_label}, {days} दिन)"
    ),
    "remove_confirm": lambda item, fridge: f"✓ {fridge['name_hi']} से \"{item}\" हटा दिया।",
    "empty_fridge": lambda fridge: f"{fridge['name_hi']} अभी खाली है। 🧊",
    "empty_all": "सब फ्रिज खाली हैं। 🧊",
    "summary_header": "🍲 *फ्रिज में क्या है* 🍲\n",
    "fridge_header": lambda fridge: f"\n📍 *{fridge['name_hi']}*",
    "item_line": lambda emoji, item_name, age: f"{emoji} {item_name} — {age} दिन",
    "cooked": "बना हुआ",
    "raw": "कच्चा",
    "help_text": (
        "📋 *FridgePal — मदद*\n\n"
        "• \"रसोई में दाल रख दी\" → खाना add करने के लिए\n"
        "• \"फ्रिज में क्या है?\" → सब फ्रिज देखने के लिए\n"
        "• \"बैठक के फ्रिज से दूध निकाल दिया\" → चीज़ हटाने के लिए\n\n"
        "🟢 = ताज़ा | 🟡 = जल्दी इस्तेमाल करें | 🔴 = आज खत्म करें"
    ),
    "reminder_header": "☀️ *फ्रिज अपडेट*\n",
    "reminder_use_soon": "⚠️ \"{item}\" ({fridge_name}) — {age} दिन पुराना, जल्दी इस्तेमाल करें।",
    "not_found": "समझ नहीं आया। \"मदद\" लिखकर commands देखें।",
    "remove_missing": lambda item, fridge: f"{fridge['name_hi']} में \"{item}\" नहीं मिला।",
    "which_fridge": "किस फ्रिज में? (रसोई / बैठक / चाची का कमरा)",
}

PA: dict[str, Template] = {
    "add_confirm": lambda item, item_type_label, fridge, days: (
        f"✓ {fridge['name_pa']} ਵਿੱਚ \"{item}\" ਪਾ ਦਿੱਤਾ। ({item_type_label}, {days} ਦਿਨ)"
    ),
    "remove_confirm": lambda item, fridge: f"✓ {fridge['name_pa']} ਤੋਂ \"{item}\" ਹਟਾ ਦਿੱਤਾ।",
    "empty_fridge": lambda fridge: f"{fridge['name_pa']} ਹੁਣੇ ਖਾਲੀ ਹੈ। 🧊",
    "empty_all": "ਸਾਰੇ ਫਰਿੱਜ ਖਾਲੀ ਹਨ। 🧊",
    "summary_header": "🍲 *ਫਰਿੱਜ ਵਿੱਚ ਕੀ ਹੈ* 🍲\n",
    "fridge_header": lambda fridge: f"\n📍 *{fridge['name_pa']}*",
    "item_line": lambda emoji, item_name, age: f"{emoji} {item_name} — {age} ਦਿਨ",
    "cooked": "ਬਣਿਆ",
    "raw": "ਕੱਚਾ",
    "help_text": (
        "📋 *FridgePal — ਮਦਦ*\n\n"
        "• \"ਰਸੋਈ ਵਿੱਚ ਦਾਲ ਰੱਖ ਦਿੱਤੀ\" → ਖਾਣਾ add ਕਰਨ ਲਈ\n"
        "• \"ਫਰਿੱਜ ਵਿੱਚ ਕੀ ਹੈ?\" → ਸਾਰੇ ਫਰਿੱਜ ਦੇਖਣ ਲਈ\n"
        "• \"ਬੈਠਕ ਵਾਲੇ ਫਰਿੱਜ ਤੋਂ ਦੁੱਧ ਕੱਢ ਦਿੱਤਾ\" → ਚੀਜ਼ ਹਟਾਉਣ ਲਈ\n\n"
        "🟢 = ਤਾਜ਼ਾ | 🟡 = ਜਲਦੀ ਵਰਤੋ | 🔴 = ਅੱਜ ਖਤਮ ਕਰੋ"
    ),
    "reminder_header": "☀️ *ਫਰਿੱਜ ਅਪਡੇਟ*\n",
    "reminder_use_soon": "⚠️ \"{item}\" ({fridge_name}) — {age} ਦਿਨ ਪੁਰਾਣਾ, ਜਲਦੀ ਵਰਤੋ।",
    "not_found": "ਸਮਝ ਨਹੀਂ ਆਇਆ। \"ਮਦਦ\" ਲਿਖ ਕੇ commands ਦੇਖੋ।",
    "remove_missing": lambda item, fridge: f"{fridge['name_pa']} ਵਿੱਚ \"{item}\" ਨਹੀਂ ਮਿਲਿਆ।",
    "which_fridge": "ਕਿਹੜੇ ਫਰਿੱਜ ਵਿੱਚ? (ਰਸੋਈ / ਬੈਠਕ / ਚਾਚੀ ਦਾ ਕਮਰਾ)",
}

EN: dict[str, Template] = {
    "add_confirm": lambda item, item_type_label, fridge, days: (
        f"✓ Added \"{item}\" to {fridge['name']} fridge. ({item_type_label}, {days} days)"
    ),
    "remove_confirm": lambda item, fridge: f"✓ Removed \"{item}\" from {fridge['name']} fridge.",
    "empty_fridge": lambda fridge: f"{fridge['name']} fridge is empty. 🧊",
    "empty_all": "All fridges are empty. 🧊",
    "summary_header": "🍲 *What's in the fridges* 🍲\n",
    "fridge_header": lambda fridge: f"\n📍 *{fridge['name']}*",
    "item_line": lambda emoji, item_name, age: f"{emoji} {item_name} — {age} days",
    "cooked": "cooked",
    "raw": "raw",
    "help_text": "📋 *FridgePal — Help*\n\n• Add: \"Put daal in the kitchen fridge\"\n• Check: \"What's in the fridge?\"\n• Remove: \"Took out milk from living room fridge\"\n\n🟢 = fresh | 🟡 = use soon | 🔴 = eat today",
    "reminder_header": "☀️ *Fridge update*\n",
    "reminder_use_soon": '⚠️ "{item}" ({fridge_name}) — {age} days, use soon.',
    "not_found": 'Didn\'t understand. Type "help" for commands.',
    "remove_missing": lambda item, fridge: f"Couldn't find \"{item}\" in {fridge['name']} fridge.",
    "which_fridge": "Which fridge? (Kitchen / Living Room / Auntie Room)",
}

LANG = {"hi": HI, "pa": PA, "en": EN}


def fridge_block(fridge: dict[str, str], items: list[dict[str, Any]], lang: str) -> str:
    """One fridge's contents, oldest first, each line with its spoilage emoji.

    `items` come from alerts.summary(), so each already has age_days and emoji.
    """
    t = LANG[lang]
    if not items:
        return t["empty_fridge"](fridge)
    lines = [t["fridge_header"](fridge)]
    for item in sorted(items, key=lambda i: -i["age_days"]):
        lines.append(t["item_line"](item["emoji"], item["name"], item["age_days"]))
    return "\n".join(lines)
