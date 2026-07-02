from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import Compte
from app.schemas.user import CompteCreate, CompteResponse

router = APIRouter(prefix="/compte", tags=["Compte"])


@router.post("", response_model=CompteResponse, status_code=201)
def create_compte(body: CompteCreate, db: Session = Depends(get_db)):
    compte = Compte(
        date_creation=datetime.now(),
        circonscription_id=body.circonscription_id,
        consentements=body.consentements,
    )
    db.add(compte)
    db.commit()
    db.refresh(compte)
    return compte
