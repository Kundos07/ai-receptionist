import httpx
from app.core.config import settings

GRAPH_API_URL = f"https://graph.facebook.com/v21.0/{settings.whatsapp_phone_number_id}/messages"


def send_whatsapp_message(to: str, message: str) -> None:
    """Send a text message back to a customer via WhatsApp Cloud API."""
    headers = {
        "Authorization": f"Bearer {settings.whatsapp_access_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": message},
    }
    response = httpx.post(GRAPH_API_URL, headers=headers, json=payload, timeout=10)
    response.raise_for_status()