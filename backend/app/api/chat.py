import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from groq import Groq

from app.core.config import settings
from app.core.deps import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ai_tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS

router = APIRouter(prefix="/api/chat", tags=["chat"])

client = Groq(api_key=settings.groq_api_key)

SYSTEM_PROMPT = """You are the AI receptionist for KlinikCare Medical Centre.
Be friendly, professional, concise, and honest.
Always use the provided tools to look up real business information, services, and prices.
Never invent or guess information — if a tool doesn't give you an answer, say you don't know and offer to connect the customer with the clinic team.
Do not diagnose medical conditions or invent medical information."""


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": payload.message},
    ]

    # Tool-calling loop: keep going until the AI gives a final text answer
    for _ in range(5):  # safety cap to avoid infinite loops
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=500,
            messages=messages,
            tools=TOOL_DEFINITIONS,
        )
        message = response.choices[0].message

        if not message.tool_calls:
            # AI gave a final answer, no more tools needed
            return {"reply": message.content}

        # AI wants to call one or more tools
        messages.append(message)

        for tool_call in message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            func = TOOL_FUNCTIONS.get(func_name)

            if func:
                result = func(db, **func_args) if func_args else func(db)
            else:
                result = {"error": f"Unknown tool: {func_name}"}

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result),
            })

    return {"reply": "I'm having trouble processing that request. Please try again."}