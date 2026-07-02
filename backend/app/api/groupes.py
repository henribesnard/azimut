from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.aggregates import GroupePositionScrutin
from app.models.legislatif import Scrutin
from app.models.referentiel import GroupePolitique
from app.schemas.aggregates import (
    GroupePositionScrutinSchema,
    GroupePositionsResponse,
)

router = APIRouter(prefix="/groupes", tags=["Groupes"])


@router.get("/{groupe_id}/positions", response_model=GroupePositionsResponse)
def get_groupe_positions(
    groupe_id: UUID,
    since: date | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    groupe = db.query(GroupePolitique).filter(GroupePolitique.id == groupe_id).first()
    if not groupe:
        raise HTTPException(status_code=404, detail="Groupe non trouvé")

    query = (
        db.query(GroupePositionScrutin, Scrutin)
        .join(Scrutin, GroupePositionScrutin.scrutin_id == Scrutin.id)
        .filter(GroupePositionScrutin.groupe_id == groupe_id)
    )

    if since:
        query = query.filter(Scrutin.date >= since)

    query = query.order_by(Scrutin.date.desc()).offset(offset).limit(limit)
    rows = query.all()

    positions = [
        GroupePositionScrutinSchema(
            scrutin_id=gps.scrutin_id,
            scrutin_date=scrutin.date,
            n_pour=gps.n_pour,
            n_contre=gps.n_contre,
            n_abstention=gps.n_abstention,
            n_present=gps.n_present,
            position_signee=gps.position_signee,
            cohesion=gps.cohesion,
        )
        for gps, scrutin in rows
    ]

    return GroupePositionsResponse(
        groupe_id=groupe.id,
        groupe_code=groupe.code,
        positions=positions,
    )
