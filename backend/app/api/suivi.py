from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import Suivi
from app.schemas.user import SuiviCreate, SuiviResponse

router = APIRouter(prefix="/suivi", tags=["Suivi"])


@router.post("", response_model=SuiviResponse, status_code=201)
def create_suivi(
    body: SuiviCreate,
    compte_id: UUID,
    db: Session = Depends(get_db),
):
    existing = (
        db.query(Suivi)
        .filter(Suivi.compte_id == compte_id, Suivi.elu_id == body.elu_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Suivi déjà existant")

    suivi = Suivi(
        compte_id=compte_id,
        elu_id=body.elu_id,
        date=datetime.now(),
    )
    db.add(suivi)
    db.commit()
    db.refresh(suivi)
    return suivi


@router.delete("/{elu_id}", status_code=204)
def delete_suivi(
    elu_id: UUID,
    compte_id: UUID,
    db: Session = Depends(get_db),
):
    suivi = (
        db.query(Suivi)
        .filter(Suivi.compte_id == compte_id, Suivi.elu_id == elu_id)
        .first()
    )
    if not suivi:
        raise HTTPException(status_code=404, detail="Suivi non trouvé")

    db.delete(suivi)
    db.commit()
