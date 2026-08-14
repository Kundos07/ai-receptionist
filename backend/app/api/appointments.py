from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date, time

from app.core.deps import get_db
from app.models import Business, Appointment, AppointmentStatus
from app.schemas.appointment import AppointmentCreate, AppointmentOut, AvailabilityResponse
from app.services.availability import is_slot_available

router = APIRouter(prefix="/api/appointments", tags=["appointments"])


@router.get("/availability", response_model=AvailabilityResponse)
def check_availability(
    service_id: str = Query(...),
    appointment_date: date = Query(...),
    appointment_time: time = Query(...),
    db: Session = Depends(get_db),
):
    business = db.query(Business).first()
    available = is_slot_available(
        db, business.id, service_id, appointment_date, appointment_time
    )
    return {"available": available}


@router.post("", response_model=AppointmentOut)
def create_appointment(payload: AppointmentCreate, db: Session = Depends(get_db)):
    business = db.query(Business).first()

    # Final backend-side check, per PRD section 11 — never trust the earlier check alone
    available = is_slot_available(
        db, business.id, payload.service_id, payload.appointment_date, payload.appointment_time
    )
    if not available:
        raise HTTPException(status_code=409, detail="This time slot is no longer available")

    appointment = Appointment(
        business_id=business.id,
        customer_id=payload.customer_id,
        service_id=payload.service_id,
        appointment_date=payload.appointment_date,
        appointment_time=payload.appointment_time,
        status=AppointmentStatus.CONFIRMED.value,  # MVP auto-confirms, per PRD section 9
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


@router.patch("/{appointment_id}/cancel", response_model=AppointmentOut)
def cancel_appointment(appointment_id: str, db: Session = Depends(get_db)):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    appointment.status = AppointmentStatus.CANCELLED.value
    db.commit()
    db.refresh(appointment)
    return appointment