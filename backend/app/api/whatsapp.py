from fastapi import APIRouter, Depends, Request, Query, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.deps import get_db
from app.services.whatsapp import send_whatsapp_message
from app.models import Business, Conversation, Customer
from app.api.chat import run_chat_turn  # we'll extract this shared logic next

router = APIRouter(prefix="/webhook/whatsapp", tags=["whatsapp"])


@router.get("")
def verify_webhook(
    hub_mode: str = Query(alias="hub.mode"),
    hub_verify_token: str = Query(alias="hub.verify_token"),
    hub_challenge: str = Query(alias="hub.challenge"),
):
    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token:
        return int(hub_challenge)
    raise HTTPException(status_code=403, detail="Verification failed")


@router.post("")
async def receive_message(request: Request, db: Session = Depends(get_db)):
    payload = await request.json()

    try:
        entry = payload["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]

        if "messages" not in value:
            return {"status": "ignored"}

        message = value["messages"][0]
        from_number = message["from"]
        text = message.get("text", {}).get("body", "")

        if not text:
            return {"status": "ignored"}

        business = db.query(Business).first()

        # Find an existing open conversation for this phone number, or start a new one
        existing_customer = (
            db.query(Customer)
            .filter(Customer.business_id == business.id, Customer.phone == from_number)
            .first()
        )

        conversation = None
        if existing_customer:
            conversation = (
                db.query(Conversation)
                .filter(
                    Conversation.customer_id == existing_customer.id,
                    Conversation.status != "CLOSED",
                )
                .order_by(Conversation.updated_at.desc())
                .first()
            )

        if not conversation:
            conversation = Conversation(
                business_id=business.id,
                customer_id=existing_customer.id if existing_customer else None,
                status="OPEN",
            )
            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        reply = run_chat_turn(db, conversation, text)

        send_whatsapp_message(from_number, reply)

    except (KeyError, IndexError):
        pass

    return {"status": "ok"}