from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.aggregates import GroupePositionScrutin
from app.models.editorial import Argument, Theme, VoteCard, VoteTheme
from app.models.legislatif import Scrutin, VoteNominatif
from app.models.referentiel import GroupePolitique
from app.schemas.editorial import (
    ArgumentSchema,
    GroupePositionSchema,
    ThemeWithPoids,
    VoteCardListItem,
    VoteDetailResponse,
)
from app.schemas.legislatif import ScrutinMinimal, VoteNominatifResponse

router = APIRouter(prefix="/votes", tags=["Votes"])


@router.get("", response_model=list[VoteCardListItem])
def list_votes(
    theme: str | None = None,
    since: date | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = (
        db.query(VoteCard)
        .join(Scrutin, VoteCard.scrutin_id == Scrutin.id)
        .filter(VoteCard.statut == "publie")
    )

    if theme:
        query = query.join(VoteTheme).join(Theme).filter(Theme.libelle == theme)
    if since:
        query = query.filter(Scrutin.date >= since)

    query = query.order_by(Scrutin.date.desc()).offset(offset).limit(limit)
    cards = query.all()

    results = []
    for vc in cards:
        scrutin = db.query(Scrutin).filter(Scrutin.id == vc.scrutin_id).one()
        themes = _get_themes(vc.id, db)
        results.append(
            VoteCardListItem(
                id=vc.id,
                scrutin_id=vc.scrutin_id,
                titre_reformule=vc.titre_reformule,
                date=scrutin.date,
                resultat=scrutin.resultat.value,
                themes=themes,
                methodo_version=vc.methodo_version,
            )
        )
    return results


@router.get("/{vote_id}", response_model=VoteDetailResponse)
def get_vote(vote_id: UUID, db: Session = Depends(get_db)):
    vc = db.query(VoteCard).filter(VoteCard.id == vote_id).first()
    if not vc:
        raise HTTPException(status_code=404, detail="Vote card non trouvée")

    scrutin = db.query(Scrutin).filter(Scrutin.id == vc.scrutin_id).one()

    # Arguments
    args = (
        db.query(Argument)
        .filter(Argument.vote_card_id == vc.id)
        .order_by(Argument.ordre)
        .all()
    )
    args_pour = [ArgumentSchema(texte=a.texte, source_url=a.source_url) for a in args if a.sens == "pour"]
    args_contre = [ArgumentSchema(texte=a.texte, source_url=a.source_url) for a in args if a.sens == "contre"]

    # Thèmes
    themes = _get_themes(vc.id, db)

    # Positions des groupes
    gps_list = (
        db.query(GroupePositionScrutin, GroupePolitique)
        .join(GroupePolitique, GroupePositionScrutin.groupe_id == GroupePolitique.id)
        .filter(GroupePositionScrutin.scrutin_id == scrutin.id)
        .all()
    )
    groupes = []
    for gps, groupe in gps_list:
        pour_pct = (gps.n_pour / gps.n_present * 100) if gps.n_present > 0 else 0
        groupes.append(
            GroupePositionSchema(
                groupe_code=groupe.code,
                groupe_libelle=groupe.libelle,
                groupe_couleur=groupe.couleur_hex,
                n_pour=gps.n_pour,
                n_contre=gps.n_contre,
                n_abstention=gps.n_abstention,
                n_present=gps.n_present,
                position_signee=gps.position_signee,
                cohesion=gps.cohesion,
                pour_pct=round(pour_pct, 1),
            )
        )

    return VoteDetailResponse(
        id=vc.id,
        scrutin=ScrutinMinimal(
            id=scrutin.id,
            chambre=scrutin.chambre.value,
            numero=scrutin.numero,
            date=scrutin.date,
            resultat=scrutin.resultat.value,
            n_pour=scrutin.n_pour,
            n_contre=scrutin.n_contre,
            n_abstention=scrutin.n_abstention,
        ),
        titre_reformule=vc.titre_reformule,
        resume_clair=vc.resume_clair,
        ce_que_ca_change=vc.ce_que_ca_change,
        themes=themes,
        arguments_pour=args_pour,
        arguments_contre=args_contre,
        groupes=groupes,
        source_url=scrutin.source_url,
        methodo_version=vc.methodo_version,
    )


@router.get("/{vote_id}/nominatif", response_model=VoteNominatifResponse)
def get_vote_nominatif(
    vote_id: UUID,
    elu_id: UUID = Query(..., description="ID de l'élu"),
    db: Session = Depends(get_db),
):
    vc = db.query(VoteCard).filter(VoteCard.id == vote_id).first()
    if not vc:
        raise HTTPException(status_code=404, detail="Vote card non trouvée")

    vn = (
        db.query(VoteNominatif)
        .filter(
            VoteNominatif.scrutin_id == vc.scrutin_id,
            VoteNominatif.elu_id == elu_id,
        )
        .first()
    )
    if not vn:
        raise HTTPException(
            status_code=404,
            detail="Vote nominatif non trouvé pour cet élu sur ce scrutin",
        )

    return VoteNominatifResponse(
        scrutin_id=vn.scrutin_id,
        elu_id=vn.elu_id,
        position=vn.position.value,
        par_delegation=vn.par_delegation,
    )


def _get_themes(vote_card_id: UUID, db: Session) -> list[ThemeWithPoids]:
    vt_list = (
        db.query(VoteTheme, Theme)
        .join(Theme, VoteTheme.theme_id == Theme.id)
        .filter(VoteTheme.vote_card_id == vote_card_id)
        .all()
    )
    return [
        ThemeWithPoids(libelle=theme.libelle, icone=theme.icone, poids=vt.poids)
        for vt, theme in vt_list
    ]
