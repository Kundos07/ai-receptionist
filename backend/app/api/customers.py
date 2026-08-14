from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.models import Business, Customer
from app.schemas.customer import CustomerCreate, CustomerOut

router = APIRouter(prefix="/api/customers", tags=["customers"])


@router.post("", response_model=CustomerOut)
def create_or_get_customer(payload: CustomerCreate, db: Session = Depends(get_db)):
    business = db.query(Business).first()

    existing = (
        db.query(Customer)
        .filter(Customer.business_id == business.id, Customer.phone == payload.phone)
        .first()
    )
    if existing:
        return existing

    customer = Customer(
        business_id=business.id,
        full_name=payload.full_name,
        phone=payload.phone,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer