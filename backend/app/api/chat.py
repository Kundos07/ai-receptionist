from fastapi import APIRouter
from groq import Groq

from app.core.config import settings
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix="/api/chat", tags=["chat"])

client = Groq(api_key=settings.groq_api_key)

SYSTEM_PROMPT = """You are the AI receptionist for KlinikCare Medical Centre.
Be friendly, professional, concise, and honest.
Do not diagnose medical conditions or invent information you don't have.
If you don't know something, offer to connect the customer with a member of the clinic team."""


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=300,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": payload.message},
        ],
    )
    reply = response.choices[0].message.content
    return {"reply": reply}