"""WhatsApp Cloud API integration — send messages and handle incoming webhooks."""

import os
import requests

WHATSAPP_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
WHATSAPP_PHONE_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
API_URL = f"https://graph.facebook.com/v21.0/{WHATSAPP_PHONE_ID}/messages"

def send_message(to_number: str, body: str) -> dict:
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to_number,
        "type": "text",
        "text": {"preview_url": False, "body": body},
    }
    resp = requests.post(API_URL, headers=headers, json=payload, timeout=10)
    return resp.json()

def parse_webhook(body: dict) -> list[dict]:
    """Extract messages from a WhatsApp webhook payload."""
    messages = []
    try:
        for entry in body.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                for msg in value.get("messages", []):
                    messages.append({
                        "from": msg["from"],
                        "text": msg.get("text", {}).get("body", ""),
                        "msg_id": msg["id"],
                    })
    except Exception:
        pass
    return messages
