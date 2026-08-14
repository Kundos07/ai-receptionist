from app.core.database import SessionLocal
from app.models import Business, Service


def seed():
    db = SessionLocal()
    try:
        business = db.query(Business).filter_by(name="KlinikCare Medical Centre").first()

        if business:
            print("Business already exists, skipping seed.")
            return

        business = Business(
            name="KlinikCare Medical Centre",
            address="123 Clinic Road, Ibadan",
            phone="+234-800-000-0000",
            opening_hours="Monday-Friday 8:00 AM-5:00 PM",
        )
        db.add(business)
        db.flush()  # so business.id is available below

        services = [
            Service(
                business_id=business.id,
                name="General Consultation",
                description="Standard consultation with a general practitioner.",
                price=15000.00,
                duration_minutes=30,
                active=True,
            ),
            Service(
                business_id=business.id,
                name="Dental Consultation",
                description="Consultation with a dental specialist.",
                price=20000.00,
                duration_minutes=45,
                active=True,
            ),
            Service(
                business_id=business.id,
                name="Laboratory Test",
                description="Standard laboratory testing service.",
                price=10000.00,
                duration_minutes=30,
                active=True,
            ),
        ]
        db.add_all(services)
        db.commit()
        print("Seed complete: business and 3 services created.")

    finally:
        db.close()


if __name__ == "__main__":
    seed()