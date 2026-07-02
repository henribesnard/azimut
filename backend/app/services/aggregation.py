"""Calcul des agrégats publics — formules §7.3, §7.4, §7.5 de la spécification."""

from datetime import date, datetime

from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.config import settings
from app.models.aggregates import EluStats, GroupePositionScrutin
from app.models.legislatif import Position, Scrutin, VoteNominatif
from app.models.referentiel import Mandat


# ---------------------------------------------------------------------------
# Formules pures (testables sans DB)
# ---------------------------------------------------------------------------


def compute_position_signee(n_pour: int, n_contre: int) -> float:
    """§7.3 : position_signee = (n_pour - n_contre) / (n_pour + n_contre) ∈ [-1, 1]"""
    denom = n_pour + n_contre
    if denom == 0:
        return 0.0
    return (n_pour - n_contre) / denom


def compute_cohesion(position_signee: float) -> float:
    """§7.3 : cohesion = |position_signee| ∈ [0, 1]"""
    return abs(position_signee)


def compute_participation(votes_exprimes: int, scrutins_eligibles: int) -> float:
    """§7.4 : participation = votes_exprimés / scrutins_éligibles"""
    if scrutins_eligibles == 0:
        return 0.0
    return votes_exprimes / scrutins_eligibles


def compute_loyaute(votes_alignes: int, scrutins_eligibles: int) -> float:
    """§7.5 : loyauté = votes_alignés / scrutins_éligibles"""
    if scrutins_eligibles == 0:
        return 0.0
    return votes_alignes / scrutins_eligibles


def is_aligned(elu_position: Position, groupe_position_signee: float) -> bool:
    """Un élu est aligné si le signe de sa position correspond au signe du groupe."""
    if elu_position == Position.POUR:
        elu_sign = 1
    elif elu_position == Position.CONTRE:
        elu_sign = -1
    else:
        elu_sign = 0

    if groupe_position_signee > 0:
        groupe_sign = 1
    elif groupe_position_signee < 0:
        groupe_sign = -1
    else:
        groupe_sign = 0

    return elu_sign == groupe_sign


# ---------------------------------------------------------------------------
# Recalcul en base
# ---------------------------------------------------------------------------


def recompute_groupe_positions(scrutin_id, db: Session) -> list[GroupePositionScrutin]:
    """Recalcule GroupePositionScrutin pour chaque groupe ayant des votants sur ce scrutin."""
    scrutin = db.query(Scrutin).filter(Scrutin.id == scrutin_id).one()

    # Récupérer tous les votes nominatifs pour ce scrutin
    votes = db.query(VoteNominatif).filter(VoteNominatif.scrutin_id == scrutin_id).all()

    # Rattacher chaque vote à un groupe via le mandat actif à la date du scrutin
    groupe_votes: dict[str, list[Position]] = {}
    for vote in votes:
        mandat = (
            db.query(Mandat)
            .filter(
                Mandat.elu_id == vote.elu_id,
                Mandat.date_debut <= scrutin.date,
                (Mandat.date_fin.is_(None) | (Mandat.date_fin >= scrutin.date)),
            )
            .first()
        )
        if mandat:
            gid = str(mandat.groupe_id)
            groupe_votes.setdefault(gid, []).append(vote.position)

    results = []
    for gid_str, positions in groupe_votes.items():
        import uuid
        gid = uuid.UUID(gid_str)
        n_pour = sum(1 for p in positions if p == Position.POUR)
        n_contre = sum(1 for p in positions if p == Position.CONTRE)
        n_abstention = sum(1 for p in positions if p == Position.ABSTENTION)
        n_present = n_pour + n_contre + n_abstention

        pos_signee = compute_position_signee(n_pour, n_contre)
        coh = compute_cohesion(pos_signee)

        gps = GroupePositionScrutin(
            scrutin_id=scrutin_id,
            groupe_id=gid,
            n_pour=n_pour,
            n_contre=n_contre,
            n_abstention=n_abstention,
            n_present=n_present,
            position_signee=round(pos_signee, 4),
            cohesion=round(coh, 4),
        )
        db.merge(gps)
        results.append(gps)

    db.flush()
    return results


def recompute_elu_stats(elu_id, legislature_id: int, db: Session) -> EluStats:
    """Recalcule participation et loyauté pour un élu sur une législature."""
    # Trouver les mandats de l'élu dans cette législature
    mandats = (
        db.query(Mandat)
        .filter(Mandat.elu_id == elu_id)
        .all()
    )

    if not mandats:
        stats = EluStats(
            elu_id=elu_id,
            legislature_id=legislature_id,
            n_scrutins_eligibles=0,
            participation=0.0,
            loyaute=0.0,
            date_calcul=datetime.now(),
        )
        db.merge(stats)
        db.flush()
        return stats

    # Scrutins éligibles : scrutins publics pendant les mandats de l'élu
    eligible_scrutin_ids = set()
    for mandat in mandats:
        conditions = [
            Scrutin.nominatif.is_(True),
            Scrutin.date >= mandat.date_debut,
        ]
        if mandat.date_fin:
            conditions.append(Scrutin.date <= mandat.date_fin)

        scrutins = db.query(Scrutin.id).filter(and_(*conditions)).all()
        eligible_scrutin_ids.update(s[0] for s in scrutins)

    n_eligible = len(eligible_scrutin_ids)

    # Votes exprimés (pour/contre/abstention, pas non_votant)
    votes = (
        db.query(VoteNominatif)
        .filter(
            VoteNominatif.elu_id == elu_id,
            VoteNominatif.scrutin_id.in_(eligible_scrutin_ids),
            VoteNominatif.position.in_([Position.POUR, Position.CONTRE, Position.ABSTENTION]),
        )
        .all()
    )
    n_exprimes = len(votes)
    participation = compute_participation(n_exprimes, n_eligible)

    # Loyauté : sur les scrutins où l'élu a voté ET le groupe a une position claire
    tau = settings.cohesion_threshold_tau
    n_eligible_loyaute = 0
    n_alignes = 0

    for vote in votes:
        # Trouver le mandat actif de l'élu à la date du scrutin
        scrutin = db.query(Scrutin).filter(Scrutin.id == vote.scrutin_id).one()
        mandat = None
        for m in mandats:
            if m.date_debut <= scrutin.date and (m.date_fin is None or m.date_fin >= scrutin.date):
                mandat = m
                break

        if not mandat:
            continue

        # Position du groupe sur ce scrutin
        gps = (
            db.query(GroupePositionScrutin)
            .filter(
                GroupePositionScrutin.scrutin_id == vote.scrutin_id,
                GroupePositionScrutin.groupe_id == mandat.groupe_id,
            )
            .first()
        )
        if not gps or gps.cohesion < tau:
            continue

        n_eligible_loyaute += 1
        if is_aligned(vote.position, gps.position_signee):
            n_alignes += 1

    loyaute = compute_loyaute(n_alignes, n_eligible_loyaute)

    stats = EluStats(
        elu_id=elu_id,
        legislature_id=legislature_id,
        n_scrutins_eligibles=n_eligible,
        participation=round(participation, 4),
        loyaute=round(loyaute, 4),
        date_calcul=datetime.now(),
    )
    db.merge(stats)
    db.flush()
    return stats
