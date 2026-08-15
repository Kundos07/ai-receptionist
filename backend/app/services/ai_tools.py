from datetime import datetime
from sqlalchemy.orm import Session
from app.models import Business, Service, Customer, Appointment, AppointmentStatus
from app.services.availability import is_slot_available


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_business_information",
            "description": "Get the clinic's name, address, phone number, and opening hours.",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_services",
            "description": "Get the list of available services the clinic offers, including prices and durations.",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_service_details",
            "description": "Get details about a single service by its name (e.g. 'General Consultation').",
            "parameters": {
                "type": "object",
                "properties": {
                    "service_name": {
                        "type": "string",
                        "description": "The name of the service to look up.",
                    }
                },
                "required": ["service_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_available_slot",
            "description": "Check if a specific date and time is available for a given service.",
            "parameters": {
                "type": "object",
                "properties": {
                    "service_name": {"type": "string", "description": "Name of the service."},
                    "date": {"type": "string", "description": "Date in YYYY-MM-DD format."},
                    "time": {"type": "string", "description": "Time in HH:MM 24-hour format."},
                },
                "required": ["service_name", "date", "time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_customer",
            "description": "Create or retrieve a customer record using their full name and phone number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "full_name": {"type": "string"},
                    "phone": {"type": "string"},
                },
                "required": ["full_name", "phone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_appointment",
            "description": "Book an appointment after confirming the slot is available and the customer exists. Always call check_available_slot first.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_phone": {"type": "string", "description": "The customer's phone number, used to find their record."},
                    "service_name": {"type": "string"},
                    "date": {"type": "string", "description": "Date in YYYY-MM-DD format."},
                    "time": {"type": "string", "description": "Time in HH:MM 24-hour format."},
                },
                "required": ["customer_phone", "service_name", "date", "time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_appointment",
            "description": "Cancel an existing appointment using the customer's phone number and the appointment date/time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_phone": {"type": "string"},
                    "date": {"type": "string", "description": "Date in YYYY-MM-DD format."},
                    "time": {"type": "string", "description": "Time in HH:MM 24-hour format."},
                },
                "required": ["customer_phone", "date", "time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "request_human_support",
            "description": "Escalate the conversation to a human staff member when the AI cannot help or the customer explicitly asks to speak to a person.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reason": {"type": "string", "description": "Brief reason for the escalation."}
                },
                "required": ["reason"],
            },
        },
    },
]


def get_business_information(db: Session) -> dict:
    business = db.query(Business).first()
    if not business:
        return {"error": "No business found"}
    return {
        "name": business.name,
        "address": business.address,
        "phone": business.phone,
        "opening_hours": business.opening_hours,
    }


def get_services(db: Session) -> dict:
    services = db.query(Service).filter(Service.active == True).all()
    return {
        "services": [
            {
                "name": s.name,
                "description": s.description,
                "price": f"₦{s.price:,.2f}",
                "duration_minutes": s.duration_minutes,
            }
            for s in services
        ]
    }


def _find_service_by_name(db: Session, service_name: str):
    return (
        db.query(Service)
        .filter(Service.name.ilike(f"%{service_name}%"), Service.active == True)
        .first()
    )


def get_service_details(db: Session, service_name: str) -> dict:
    service = _find_service_by_name(db, service_name)
    if not service:
        return {"error": f"No service found matching '{service_name}'"}
    return {
        "name": service.name,
        "description": service.description,
        "price": f"₦{service.price:,.2f}",
        "duration_minutes": service.duration_minutes,
    }


def check_available_slot(db: Session, service_name: str, date: str, time: str) -> dict:
    business = db.query(Business).first()
    service = _find_service_by_name(db, service_name)
    if not service:
        return {"error": f"No service found matching '{service_name}'"}

    try:
        parsed_date = datetime.strptime(date, "%Y-%m-%d").date()
        parsed_time = datetime.strptime(time, "%H:%M").time()
    except ValueError:
        return {"error": "Invalid date or time format. Use YYYY-MM-DD and HH:MM."}

    available = is_slot_available(db, business.id, service.id, parsed_date, parsed_time)
    return {"available": available, "service": service.name, "date": date, "time": time}


def create_customer(db: Session, full_name: str, phone: str) -> dict:
    business = db.query(Business).first()
    existing = (
        db.query(Customer)
        .filter(Customer.business_id == business.id, Customer.phone == phone)
        .first()
    )
    if existing:
        return {"customer_id": str(existing.id), "full_name": existing.full_name, "phone": existing.phone}

    customer = Customer(business_id=business.id, full_name=full_name, phone=phone)
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return {"customer_id": str(customer.id), "full_name": customer.full_name, "phone": customer.phone}


def create_appointment(db: Session, customer_phone: str, service_name: str, date: str, time: str) -> dict:
    business = db.query(Business).first()
    service = _find_service_by_name(db, service_name)
    if not service:
        return {"error": f"No service found matching '{service_name}'"}

    customer = (
        db.query(Customer)
        .filter(Customer.business_id == business.id, Customer.phone == customer_phone)
        .first()
    )
    if not customer:
        return {"error": "Customer not found. Create the customer first using create_customer."}

    try:
        parsed_date = datetime.strptime(date, "%Y-%m-%d").date()
        parsed_time = datetime.strptime(time, "%H:%M").time()
    except ValueError:
        return {"error": "Invalid date or time format. Use YYYY-MM-DD and HH:MM."}

    available = is_slot_available(db, business.id, service.id, parsed_date, parsed_time)
    if not available:
        return {"error": "This time slot is no longer available. Please suggest checking another time."}

    appointment = Appointment(
        business_id=business.id,
        customer_id=customer.id,
        service_id=service.id,
        appointment_date=parsed_date,
        appointment_time=parsed_time,
        status=AppointmentStatus.CONFIRMED.value,
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return {
        "appointment_id": str(appointment.id),
        "service": service.name,
        "date": date,
        "time": time,
        "status": appointment.status,
    }


def cancel_appointment(db: Session, customer_phone: str, date: str, time: str) -> dict:
    business = db.query(Business).first()
    customer = (
        db.query(Customer)
        .filter(Customer.business_id == business.id, Customer.phone == customer_phone)
        .first()
    )
    if not customer:
        return {"error": "Customer not found."}

    try:
        parsed_date = datetime.strptime(date, "%Y-%m-%d").date()
        parsed_time = datetime.strptime(time, "%H:%M").time()
    except ValueError:
        return {"error": "Invalid date or time format. Use YYYY-MM-DD and HH:MM."}

    appointment = (
        db.query(Appointment)
        .filter(
            Appointment.customer_id == customer.id,
            Appointment.appointment_date == parsed_date,
            Appointment.appointment_time == parsed_time,
            Appointment.status.in_(["PENDING", "CONFIRMED"]),
        )
        .first()
    )
    if not appointment:
        return {"error": "No matching appointment found to cancel."}

    appointment.status = AppointmentStatus.CANCELLED.value
    db.commit()
    return {"appointment_id": str(appointment.id), "status": "CANCELLED"}


def request_human_support(db: Session, reason: str) -> dict:
    return {"escalated": True, "reason": reason}


TOOL_FUNCTIONS = {
    "get_business_information": get_business_information,
    "get_services": get_services,
    "get_service_details": get_service_details,
    "check_available_slot": check_available_slot,
    "check_available_slot": check_available_slot,
    "create_customer": create_customer,
    "create_appointment": create_appointment,
    "cancel_appointment": cancel_appointment,
    "request_human_support": request_human_support,
}