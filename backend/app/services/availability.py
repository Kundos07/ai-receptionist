from datetime import date, time, datetime, timedelta
from sqlalchemy.orm import Session

from app.models import Appointment, Service


def _to_datetime(d: date, t: time) -> datetime:
    return datetime.combine(d, t)


def is_slot_available(
    db: Session,
    business_id,
    service_id,
    appointment_date: date,
    appointment_time: time,
    exclude_appointment_id=None,
) -> bool:
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        return False

    new_start = _to_datetime(appointment_date, appointment_time)
    new_end = new_start + timedelta(minutes=service.duration_minutes)

    query = (
        db.query(Appointment)
        .join(Service, Appointment.service_id == Service.id)
        .filter(
            Appointment.business_id == business_id,
            Appointment.appointment_date == appointment_date,
            Appointment.status.in_(["PENDING", "CONFIRMED"]),
        )
    )
    if exclude_appointment_id:
        query = query.filter(Appointment.id != exclude_appointment_id)

    existing_appointments = query.all()

    for appt in existing_appointments:
        existing_service = db.query(Service).filter(Service.id == appt.service_id).first()
        existing_start = _to_datetime(appt.appointment_date, appt.appointment_time)
        existing_end = existing_start + timedelta(minutes=existing_service.duration_minutes)

        # Standard interval overlap check
        if existing_start < new_end and existing_end > new_start:
            return False

    return True