from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.models import Business
from app.schemas.business import BusinessOut

router = APIRouter(prefix="/api/business", tags=["business"])


@router.get("", response_model=BusinessOut)
def get_business(db: Session = Depends(get_db)):
    business = db.query(Business).first()
    if not business:
        raise HTTPException(status_code=404, detail="No business configured")
    return business