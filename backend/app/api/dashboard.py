from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.deps import get_db
from app.models import Business, Customer, Appointment, Conversation, Message
from app.schemas.dashboard import (
    OverviewOut,
    AppointmentSummaryOut,
    ConversationSummaryOut,
    ConversationDetailOut,
    MessageOut,
)

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/overview", response_model=OverviewOut)
def get_overview(db: Session = Depends(get_db)):
    business = db.query(Business).first()

    total_customers = db.query(Customer).filter(Customer.business_id == business.id).count()
    total_appointments = db.query(Appointment).filter(Appointment.business_id == business.id).count()
    upcoming_appointments = (
        db.query(Appointment)
        .filter(
            Appointment.business_id == business.id,
            Appointment.appointment_date >= date.today(),
            Appointment.status.in_(["PENDING", "CONFIRMED"]),
        )
        .count()
    )
    conversations_needing_attention = (
        db.query(Conversation)
        .filter(Conversation.business_id == business.id, Conversation.status == "HUMAN_REQUIRED")
        .count()
    )

    return {
        "total_customers": total_customers,
        "total_appointments": total_appointments,
        "upcoming_appointments": upcoming_appointments,
        "conversations_needing_attention": conversations_needing_attention,
    }


@router.get("/appointments", response_model=list[AppointmentSummaryOut])
def list_appointments(db: Session = Depends(get_db)):
    business = db.query(Business).first()
    appointments = (
        db.query(Appointment)
        .filter(Appointment.business_id == business.id)
        .order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc())
        .all()
    )

    result = []
    for a in appointments:
        result.append({
            "id": a.id,
            "customer_name": a.customer.full_name if a.customer else "Unknown",
            "service_name": a.service.name if a.service else "Unknown",
            "appointment_date": a.appointment_date,
            "appointment_time": a.appointment_time,
            "status": a.status,
        })
    return result


@router.get("/conversations", response_model=list[ConversationSummaryOut])
def list_conversations(db: Session = Depends(get_db)):
    business = db.query(Business).first()
    conversations = (
        db.query(Conversation)
        .filter(Conversation.business_id == business.id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )

    result = []
    for c in conversations:
        last_msg = (
            db.query(Message)
            .filter(Message.conversation_id == c.id)
            .order_by(Message.created_at.desc())
            .first()
        )
        result.append({
            "id": c.id,
            "customer_name": c.customer.full_name if c.customer else None,
            "last_message": last_msg.content if last_msg else None,
            "status": c.status,
            "updated_at": c.updated_at,
        })
    return result


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailOut)
def get_conversation_detail(conversation_id: str, db: Session = Depends(get_db)):
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.created_at)
        .all()
    )

    return {
        "id": conversation.id,
        "customer_name": conversation.customer.full_name if conversation.customer else None,
        "status": conversation.status,
        "messages": messages,
    }