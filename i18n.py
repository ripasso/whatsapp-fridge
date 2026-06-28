"""Templates for WhatsApp messages in Hindi, Punjabi, and English."""

from typing import Any, Callable

Template = Callable[..., str]

def _emoji(age_days: int, cooked: bool, spoilage: dict[str, int]) -> str:
    """Return spoilage emoji for an item."""
    days_warn = spoilage["cooked_days_warn"] if cooked else spoilage["raw_default_days"]
    days_crit = spoilage["cooked_days_critical"] if cooked else spoilage.get("raw_meat_days", 2)
    if age_days >= days_crit:
        return "🔴"
    elif age_days >= days_warn:
        return "🟡"
    return "🟢"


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
    "reminder_header": "☀️ *सुबह का फ्रिज अपडेट*\n",
    "reminder_use_soon": "⚠️ \"{item}\" ({fridge_name}) — {age} दिन पुराना, जल्दी इस्तेमाल करें।",
    "not_found": "समझ नहीं आया। \"मदद\" लिखकर commands देखें।",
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
    "reminder_header": "☀️ *ਸਵੇਰ ਦਾ ਫਰਿੱਜ ਅਪਡੇਟ*\n",
    "reminder_use_soon": "⚠️ \"{item}\" ({fridge_name}) — {age} ਦਿਨ ਪੁਰਾਣਾ, ਜਲਦੀ ਵਰਤੋ।",
    "not_found": "ਸਮਝ ਨਹੀਂ ਆਇਆ। \"ਮਦਦ\" ਲਿਖ ਕੇ commands ਦੇਖੋ।",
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
    "reminder_header": "☀️ *Morning fridge update*\n",
    "reminder_use_soon": '⚠️ "{item}" ({fridge_name}) — {age} days, use soon.',
    "not_found": 'Didn\'t understand. Type "help" for commands.',
}

LANG = {"hi": HI, "pa": PA, "en": EN}
