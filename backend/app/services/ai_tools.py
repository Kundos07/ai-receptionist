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
]

from sqlalchemy.orm import Session
from app.models import Business, Service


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
                "price": str(s.price),
                "duration_minutes": s.duration_minutes,
            }
            for s in services
        ]
    }


def get_service_details(db: Session, service_name: str) -> dict:
    service = (
        db.query(Service)
        .filter(Service.name.ilike(f"%{service_name}%"), Service.active == True)
        .first()
    )
    if not service:
        return {"error": f"No service found matching '{service_name}'"}
    return {
        "name": service.name,
        "description": service.description,
        "price": str(service.price),
        "duration_minutes": service.duration_minutes,
    }


TOOL_FUNCTIONS = {
    "get_business_information": get_business_information,
    "get_services": get_services,
    "get_service_details": get_service_details,
}