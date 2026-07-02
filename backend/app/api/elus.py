from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.aggregates import EluStats
from app.models.referentiel import Elu, Mandat
from app.schemas.referentiel import (
    CirconscriptionMinimal,
    EluDetailResponse,
    EluListItem,
    EluStatsSchema,
    GroupeMinimal,
    MandatSchema,
)

router = APIRouter(prefix="/elus", tags=["Élus"])


@router.get("", response_model=list[EluListItem])
def list_elus(
    type: str | None = None,
    db: Session = Depends(get_db),
):
    """Liste des élus avec mandat actif."""
    mandats = (
        db.query(Mandat)
        .filter(Mandat.date_fin.is_(None))
        .all()
    )

    results = []
    for mandat in mandats:
        elu = mandat.elu
        if type and elu.type.value != type:
            continue
        results.append(
            EluListItem(
                id=elu.id,
                type=elu.type.value,
                nom=elu.nom,
                prenom=elu.prenom,
                photo_url=elu.photo_url,
                groupe=GroupeMinimal.model_validate(mandat.groupe),
                circonscription=CirconscriptionMinimal.model_validate(mandat.circonscription),
            )
        )
    return results


@router.get("/{elu_id}", response_model=EluDetailResponse)
def get_elu(elu_id: UUID, db: Session = Depends(get_db)):
    elu = db.query(Elu).filter(Elu.id == elu_id).first()
    if not elu:
        raise HTTPException(status_code=404, detail="Élu non trouvé")

    # Mandat actuel (date_fin is None)
    mandat = (
        db.query(Mandat)
        .filter(Mandat.elu_id == elu_id, Mandat.date_fin.is_(None))
        .first()
    )

    mandat_schema = None
    if mandat:
        mandat_schema = MandatSchema(
            id=mandat.id,
            groupe=GroupeMinimal.model_validate(mandat.groupe),
            circonscription=CirconscriptionMinimal.model_validate(mandat.circonscription),
            date_debut=mandat.date_debut,
            date_fin=mandat.date_fin,
        )

    # Stats
    stats_row = db.query(EluStats).filter(EluStats.elu_id == elu_id).first()
    stats = None
    if stats_row:
        stats = EluStatsSchema(
            n_scrutins_eligibles=stats_row.n_scrutins_eligibles,
            participation=stats_row.participation,
            loyaute=stats_row.loyaute,
        )

    return EluDetailResponse(
        id=elu.id,
        type=elu.type.value,
        nom=elu.nom,
        prenom=elu.prenom,
        photo_url=elu.photo_url,
        actif=elu.actif,
        mandat_actuel=mandat_schema,
        stats=stats,
    )
