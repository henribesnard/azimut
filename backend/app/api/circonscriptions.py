import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.referentiel import Elu, Mandat
from app.schemas.referentiel import (
    CirconscriptionMinimal,
    CirconscriptionResolveResponse,
    EluListItem,
    GroupeMinimal,
)
from app.services.geo import resolve_circonscription

router = APIRouter(prefix="/circonscriptions", tags=["Circonscriptions"])


@router.get("/resolve", response_model=CirconscriptionResolveResponse)
def resolve(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
    db: Session = Depends(get_db),
):
    circo = asyncio.run(resolve_circonscription(lat, lng, db))
    if not circo:
        raise HTTPException(
            status_code=404,
            detail="Aucune circonscription trouvée pour ces coordonnées",
        )

    # Élus rattachés à cette circonscription (mandat actif)
    mandats = (
        db.query(Mandat)
        .filter(Mandat.circonscription_id == circo.id, Mandat.date_fin.is_(None))
        .all()
    )

    elus = []
    for m in mandats:
        elu = db.query(Elu).filter(Elu.id == m.elu_id).one()
        elus.append(
            EluListItem(
                id=elu.id,
                type=elu.type.value,
                nom=elu.nom,
                prenom=elu.prenom,
                photo_url=elu.photo_url,
                groupe=GroupeMinimal.model_validate(m.groupe),
                circonscription=CirconscriptionMinimal.model_validate(m.circonscription),
            )
        )

    return CirconscriptionResolveResponse(
        circonscription=CirconscriptionMinimal.model_validate(circo),
        elus=elus,
    )
