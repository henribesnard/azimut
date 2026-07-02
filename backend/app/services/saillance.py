"""Calcul du score de saillance — §7.7 de la spécification."""

from datetime import date

from sqlalchemy.orm import Session

from app.config import settings
from app.models.aggregates import ScrutinSaillance
from app.models.legislatif import Scrutin


def compute_serre(n_pour: int, n_contre: int) -> float:
    """Score « serré » : plus le résultat est marginal, plus le vote est notable."""
    total = n_pour + n_contre
    if total == 0:
        return 0.0
    return 1.0 - abs(n_pour - n_contre) / total


def compute_fraicheur(scrutin_date: date, reference_date: date | None = None) -> float:
    """Décroissance exponentielle avec demi-vie de 30 jours."""
    ref = reference_date or date.today()
    days_old = (ref - scrutin_date).days
    if days_old < 0:
        return 1.0
    half_life = 30
    return 2 ** (-days_old / half_life)


def compute_saillance_score(
    n_pour: int,
    n_contre: int,
    scrutin_date: date,
    structurant: float = 0.5,
    couverture: float = 0.5,
    reference_date: date | None = None,
) -> tuple[float, dict]:
    """Calcule le score de saillance et ses composantes.

    Retourne (score, composantes_dict).
    """
    serre = compute_serre(n_pour, n_contre)
    fraicheur = compute_fraicheur(scrutin_date, reference_date)

    composantes = {
        "serre": round(serre, 4),
        "structurant": round(structurant, 4),
        "couverture": round(couverture, 4),
        "fraicheur": round(fraicheur, 4),
    }

    score = (
        settings.saillance_beta_serre * serre
        + settings.saillance_beta_structurant * structurant
        + settings.saillance_beta_couverture * couverture
        + settings.saillance_beta_fraicheur * fraicheur
    )
    return round(score, 4), composantes


def recompute_saillance(scrutin_id, db: Session) -> ScrutinSaillance:
    """Calcule et persiste le score de saillance pour un scrutin."""
    scrutin = db.query(Scrutin).filter(Scrutin.id == scrutin_id).one()

    score, composantes = compute_saillance_score(
        n_pour=scrutin.n_pour,
        n_contre=scrutin.n_contre,
        scrutin_date=scrutin.date,
    )

    ss = ScrutinSaillance(
        scrutin_id=scrutin_id,
        score=score,
        composantes=composantes,
        methodo_version=settings.methodo_version,
    )
    db.merge(ss)
    db.flush()
    return ss
