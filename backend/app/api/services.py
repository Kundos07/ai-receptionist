from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.models import Service
from app.schemas.service import ServiceOut

router = APIRouter(prefix="/api/services", tags=["services"])


@router.get("", response_model=list[ServiceOut])
def get_services(db: Session = Depends(get_db)):
    return db.query(Service).filter(Service.active == True).all()