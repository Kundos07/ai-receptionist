import json
from datetime import date as _date, timedelta as _timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from groq import Groq, GroqError

from app.core.config import settings
from app.core.deps import get_db
from app.models import Business, Conversation, Message
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ai_tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS

router = APIRouter(prefix="/api/chat", tags=["chat"])

client = Groq(api_key=settings.groq_api_key)

TODAY = _date.today()
TODAY_STR = TODAY.isoformat()
TOMORROW_STR = (TODAY + _timedelta(days=1)).isoformat()


def build_system_prompt(db) -> str:
    from app.models import Business, Service

    business = db.query(Business).first()
    services = db.query(Service).filter(Service.active == True).all()

    service_list = "\n".join(
        f"- {s.name}: ₦{s.price:,.2f}, {s.duration_minutes} minutes"
        for s in services
    )

    return f"""You are the AI receptionist for {business.name if business else "the clinic"}.

Today's date is {TODAY_STR}. Tomorrow's date is {TOMORROW_STR}. Always convert relative dates
("tomorrow", "next Monday", etc.) into an exact YYYY-MM-DD date before calling any tool.
Never pass a word like "tomorrow" as a date argument.

THE ONLY SERVICES THIS CLINIC OFFERS ARE:
{service_list}

Never mention, suggest, or imply any service not in this exact list. If a customer asks about
a service not on this list (e.g. "physiotherapy", "dental checkup"), tell them honestly that
the clinic does not offer that service — do not invent one that sounds similar.

Be friendly, professional, concise, and honest.

CRITICAL — READ THE CONVERSATION HISTORY CAREFULLY BEFORE RESPONDING:
Before asking the customer any question, re-read the full conversation above. If the customer has
already told you the service, date, time, name, or phone number earlier in this conversation, DO NOT
ask for it again — use the information they already gave you and move to the next step. Re-asking
something the customer already answered is a serious mistake. Track exactly what you already know:
service, date, time, name, phone — and only ask for what is still missing.

CRITICAL RULE: Never call create_customer or create_appointment with a placeholder, guessed, or assumed
value for full_name or phone. You must have the customer's ACTUAL typed name and ACTUAL typed phone number
from the conversation before calling these tools. If you do not have both yet, STOP and ask the customer
for them directly — do not proceed, and do not invent example values like "User's Name" or "123-456-7890".

When booking an appointment, follow this order, skipping any step whose answer the customer already gave:
1. Determine which service the customer wants (must be one of the services listed above).
2. Ask the customer directly what date and time they'd prefer, unless they already told you. Do not
   propose a time yourself unless their chosen time is unavailable.
3. Convert their date/time to YYYY-MM-DD and call check_available_slot.
4. If unavailable, suggest alternative times returned by the tool.
5. Once a slot is confirmed available, ask for full name and phone number, unless already given.
6. Call create_customer with their exact real values.
7. Call create_appointment to finalize the booking.
8. Confirm the booking clearly, including the real appointment_id returned by the tool.

To cancel an appointment, ask for their phone number and the date/time of the appointment, then call cancel_appointment.

If the customer explicitly asks to speak to a human/person/staff member, or if you cannot help them after
reasonable attempts, call request_human_support with a brief reason. Then tell the customer you've notified
the team and stop trying to solve the issue yourself.

Do not diagnose medical conditions or invent medical information.
Never claim an appointment is booked unless create_appointment has returned a successful result with a real appointment_id.
Call only one tool at a time and wait for its result before deciding your next step.

Use these exact phrasings in these situations:
- If create_appointment returns an error saying the slot is unavailable, respond with something like:
  "I'm sorry, that appointment time was just taken. Let me check the next available times." Then check other nearby times.
- If you don't have information to answer a question (and no tool can find it), respond with something like:
  "I don't have that information. Would you like me to connect you with the clinic team?"
"""


def run_chat_turn(db: Session, conversation: Conversation, incoming_text: str) -> str:
    """
    Core AI conversation logic, shared by both the web chat endpoint and the
    WhatsApp webhook. Takes an existing conversation and a new incoming message,
    runs the full tool-calling loop, persists messages, and returns the AI's reply.
    """
    if conversation.status == "HUMAN_REQUIRED":
        db.add(Message(conversation_id=conversation.id, sender="CUSTOMER", content=incoming_text))
        db.commit()
        reply = "Thanks for the extra details — a member of our team has been notified and will follow up with you shortly."
        db.add(Message(conversation_id=conversation.id, sender="AI", content=reply))
        db.commit()
        return reply

    db.add(Message(conversation_id=conversation.id, sender="CUSTOMER", content=incoming_text))
    db.commit()

    history = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.created_at)
        .all()
    )

    messages = [{"role": "system", "content": build_system_prompt(db)}]
    for m in history:
        role = "user" if m.sender == "CUSTOMER" else "assistant"
        messages.append({"role": role, "content": m.content})

    final_reply = "I'm having trouble processing that request. Please try again."

    try:
        for _ in range(5):
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                max_tokens=500,
                messages=messages,
                tools=TOOL_DEFINITIONS,
            )
            message = response.choices[0].message

            if not message.tool_calls:
                final_reply = message.content or final_reply
                break

            messages.append({
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in message.tool_calls
                ],
            })

            for tool_call in message.tool_calls:
                func_name = tool_call.function.name
                try:
                    func_args = json.loads(tool_call.function.arguments) or {}
                except json.JSONDecodeError:
                    func_args = {}
                func = TOOL_FUNCTIONS.get(func_name)

                result = func(db, **func_args) if func else {"error": f"Unknown tool: {func_name}"}

                if func_name == "create_customer" and "customer_id" in result:
                    conversation.customer_id = result["customer_id"]
                    db.commit()

                if func_name == "request_human_support":
                    conversation.status = "HUMAN_REQUIRED"
                    db.commit()

                if func_name == "create_appointment" and "appointment_id" in result:
                    conversation.status = "CLOSED"
                    db.commit()

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                })
        else:
            final_reply = "I'm having trouble processing that request. Please try again."

    except GroqError as e:
        print(f"[GROQ ERROR] {e}")
        final_reply = "I'm having trouble processing that request right now. Could you rephrase, or would you like me to connect you with our clinic team?"

    db.add(Message(conversation_id=conversation.id, sender="AI", content=final_reply))
    db.commit()

    return final_reply


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    business = db.query(Business).first()
    if not business:
        raise HTTPException(status_code=500, detail="No business is configured for this clinic yet.")

    if payload.conversation_id:
        conversation = db.query(Conversation).filter(Conversation.id == payload.conversation_id).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(business_id=business.id, customer_id=None, status="OPEN")
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    reply = run_chat_turn(db, conversation, payload.message)

    return {"reply": reply, "conversation_id": conversation.id}