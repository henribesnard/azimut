from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.editorial import Axe
from app.models.onboarding import Enjeu, EnjeuAxe
from app.schemas.onboarding import AxeCoefficient, EnjeuListResponse, EnjeuResponse

router = APIRouter(prefix="/enjeux", tags=["Onboarding"])


@router.get("", response_model=EnjeuListResponse)
def list_enjeux(
    set_version: str = Query("1.0", description="Version du jeu d'enjeux"),
    db: Session = Depends(get_db),
):
    enjeux = (
        db.query(Enjeu)
        .filter(Enjeu.set_version == set_version)
        .order_by(Enjeu.ordre)
        .all()
    )

    items = []
    for e in enjeux:
        coeffs = (
            db.query(EnjeuAxe, Axe)
            .join(Axe, EnjeuAxe.axe_id == Axe.id)
            .filter(EnjeuAxe.enjeu_id == e.id)
            .all()
        )
        items.append(
            EnjeuResponse(
                id=e.id,
                position_texte=e.position_texte,
                ordre=e.ordre,
                set_version=e.set_version,
                coefficients=[
                    AxeCoefficient(axe_libelle=axe.libelle, coefficient=ea.coefficient)
                    for ea, axe in coeffs
                ],
            )
        )

    return EnjeuListResponse(set_version=set_version, enjeux=items)
