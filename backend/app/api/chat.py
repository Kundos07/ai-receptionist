import json
from datetime import date as _date, timedelta as _timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from groq import Groq, BadRequestError

from app.core.config import settings
from app.core.deps import get_db
from app.models import Business, Conversation, Message, Customer
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ai_tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS

router = APIRouter(prefix="/api/chat", tags=["chat"])

client = Groq(api_key=settings.groq_api_key)

TODAY = _date.today()
TODAY_STR = TODAY.isoformat()
TOMORROW_STR = (TODAY + _timedelta(days=1)).isoformat()

SYSTEM_PROMPT = f"""You are the AI receptionist for KlinikCare Medical Centre.

Today's date is {TODAY_STR}. Tomorrow's date is {TOMORROW_STR}. Always convert relative dates
("tomorrow", "next Monday", etc.) into an exact YYYY-MM-DD date before calling any tool.
Never pass a word like "tomorrow" as a date argument.

Be friendly, professional, concise, and honest.

Always use the provided tools to look up real business information, services, prices, and availability.
Never invent or guess information.

CRITICAL RULE: Never call create_customer or create_appointment with a placeholder, guessed, or assumed
value for full_name or phone. You must have the customer's ACTUAL typed name and ACTUAL typed phone number
from the conversation before calling these tools. If you do not have both yet, STOP and ask the customer
for them directly — do not proceed, and do not invent example values like "User's Name" or "123-456-7890".

When booking an appointment, follow this order:
1. Determine which service the customer wants.
2. Ask the customer directly what date and time they'd prefer. Wait for their actual answer.
   Do not suggest, guess, or propose a specific time yourself unless the customer's chosen time is unavailable
   (in that case, you may suggest alternatives returned by check_available_slot). Once they've told you a
   date and time, convert it to YYYY-MM-DD and call check_available_slot.
3. If unavailable, suggest they pick another time.
4. Once a slot is confirmed available, ask the customer directly: "May I have your full name and phone number?"
   Wait for their actual reply before proceeding.
5. Only after the customer has provided their real name and phone number, call create_customer with those exact values.
6. Call create_appointment to finalize the booking.
7. Confirm the booking clearly to the customer, including the real appointment_id returned by the tool.

To cancel an appointment, ask for their phone number and the date/time of the appointment, then call cancel_appointment.

If the customer explicitly asks to speak to a human/person/staff member, or if you cannot help them after
reasonable attempts, call request_human_support with a brief reason. After calling it, tell the customer
you've notified the team and someone will follow up, and stop trying to solve the issue yourself.

Do not diagnose medical conditions or invent medical information.
Never claim an appointment is booked unless create_appointment has returned a successful result with a real appointment_id.
Call only one tool at a time and wait for its result before deciding your next step.

Use these exact phrasings in these situations:
- If create_appointment returns an error saying the slot is unavailable, respond with something like:
  "I'm sorry, that appointment time was just taken. Let me check the next available times." Then check other nearby times.
- If you don't have information to answer a question (and no tool can find it), respond with something like:
  "I don't have that information. Would you like me to connect you with the clinic team?"""


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    business = db.query(Business).first()

    if payload.conversation_id:
        conversation = db.query(Conversation).filter(Conversation.id == payload.conversation_id).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(business_id=business.id, customer_id=None, status="OPEN")
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # If a conversation is already flagged for human attention, don't let the AI keep responding
    if conversation.status == "HUMAN_REQUIRED":
        db.add(Message(conversation_id=conversation.id, sender="CUSTOMER", content=payload.message))
        db.commit()
        reply = "Thanks for the extra details — a member of our team has been notified and will follow up with you shortly."
        db.add(Message(conversation_id=conversation.id, sender="AI", content=reply))
        db.commit()
        return {"reply": reply, "conversation_id": conversation.id}

    db.add(Message(conversation_id=conversation.id, sender="CUSTOMER", content=payload.message))
    db.commit()

    history = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.created_at)
        .all()
    )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in history:
        role = "user" if m.sender == "CUSTOMER" else "assistant"
        messages.append({"role": role, "content": m.content})

    final_reply = "I'm having trouble processing that request. Please try again."
    escalated = False

    try:
        for _ in range(5):
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                max_tokens=500,
                messages=messages,
                tools=TOOL_DEFINITIONS,
            )
            message = response.choices[0].message

            if not message.tool_calls:
                final_reply = message.content
                break

            messages.append({
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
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

                # Link the conversation to the customer as soon as we know who they are
                if func_name == "create_customer" and "customer_id" in result:
                    conversation.customer_id = result["customer_id"]
                    db.commit()

                # Mark the conversation for human attention
                if func_name == "request_human_support":
                    conversation.status = "HUMAN_REQUIRED"
                    db.commit()
                    escalated = True

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                })
        else:
            final_reply = "I'm having trouble processing that request. Please try again."

    except BadRequestError:
        final_reply = "I'm having trouble processing that request right now. Could you rephrase, or would you like me to connect you with our clinic team?"

    db.add(Message(conversation_id=conversation.id, sender="AI", content=final_reply))
    db.commit()

    return {"reply": final_reply, "conversation_id": conversation.id}