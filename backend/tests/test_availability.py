from datetime import date, time, timedelta

from app.services.availability import is_slot_available
from app.models import Appointment, AppointmentStatus


def test_slot_is_available_when_nothing_booked(db, business, service):
    """An empty calendar should report every slot as available."""
    tomorrow = date.today() + timedelta(days=1)
    result = is_slot_available(db, business.id, service.id, tomorrow, time(10, 0))
    assert result is True


def test_slot_is_unavailable_after_booking_same_time(db, business, service, customer):
    """Booking a slot should make that exact same slot unavailable."""
    tomorrow = date.today() + timedelta(days=1)

    appointment = Appointment(
        business_id=business.id,
        customer_id=customer.id,
        service_id=service.id,
        appointment_date=tomorrow,
        appointment_time=time(10, 0),
        status=AppointmentStatus.CONFIRMED.value,
    )
    db.add(appointment)
    db.flush()

    result = is_slot_available(db, business.id, service.id, tomorrow, time(10, 0))
    assert result is False


def test_slot_is_unavailable_when_overlapping(db, business, service, customer):
    """A 30-minute service booked at 10:00 should block 10:15 too, since they overlap."""
    tomorrow = date.today() + timedelta(days=1)

    appointment = Appointment(
        business_id=business.id,
        customer_id=customer.id,
        service_id=service.id,
        appointment_date=tomorrow,
        appointment_time=time(10, 0),
        status=AppointmentStatus.CONFIRMED.value,
    )
    db.add(appointment)
    db.flush()

    result = is_slot_available(db, business.id, service.id, tomorrow, time(10, 15))
    assert result is False


def test_slot_is_available_just_after_existing_appointment_ends(db, business, service, customer):
    """A 30-minute service booked at 10:00 ends at 10:30, so 10:30 itself should be free."""
    tomorrow = date.today() + timedelta(days=1)

    appointment = Appointment(
        business_id=business.id,
        customer_id=customer.id,
        service_id=service.id,
        appointment_date=tomorrow,
        appointment_time=time(10, 0),
        status=AppointmentStatus.CONFIRMED.value,
    )
    db.add(appointment)
    db.flush()

    result = is_slot_available(db, business.id, service.id, tomorrow, time(10, 30))
    assert result is True


def test_cancelled_appointment_does_not_block_slot(db, business, service, customer):
    """A CANCELLED appointment should not hold its slot hostage."""
    tomorrow = date.today() + timedelta(days=1)

    appointment = Appointment(
        business_id=business.id,
        customer_id=customer.id,
        service_id=service.id,
        appointment_date=tomorrow,
        appointment_time=time(10, 0),
        status=AppointmentStatus.CANCELLED.value,
    )
    db.add(appointment)
    db.flush()

    result = is_slot_available(db, business.id, service.id, tomorrow, time(10, 0))
    assert result is True