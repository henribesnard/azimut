"""Sélection des votes candidats pour le fil hebdo — §7.7 de la spécification.

Le serveur renvoie les vote_cards triées par saillance.
La personnalisation finale (pertinence personnelle) se fait côté client.
"""

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models.aggregates import ScrutinSaillance
from app.models.editorial import VoteCard, VoteTheme
from app.models.legislatif import Scrutin


def get_feed_candidates(
    db: Session,
    limit: int = 20,
    since: date | None = None,
) -> list[dict]:
    """Retourne les vote_cards publiées triées par saillance décroissante."""
    if since is None:
        since = date.today() - timedelta(days=90)

    results = (
        db.query(VoteCard, Scrutin, ScrutinSaillance)
        .join(Scrutin, VoteCard.scrutin_id == Scrutin.id)
        .join(ScrutinSaillance, ScrutinSaillance.scrutin_id == Scrutin.id)
        .filter(
            VoteCard.statut == "publie",
            Scrutin.date >= since,
        )
        .order_by(ScrutinSaillance.score.desc())
        .limit(limit)
        .all()
    )

    items = []
    for vc, scrutin, saillance in results:
        # Récupérer les thèmes
        vt_list = (
            db.query(VoteTheme)
            .filter(VoteTheme.vote_card_id == vc.id)
            .all()
        )
        themes = []
        for vt in vt_list:
            themes.append({
                "libelle": vt.theme.libelle,
                "icone": vt.theme.icone,
                "poids": vt.poids,
            })

        items.append({
            "vote_card_id": vc.id,
            "scrutin_id": scrutin.id,
            "titre_reformule": vc.titre_reformule,
            "date": scrutin.date,
            "resultat": scrutin.resultat.value,
            "themes": themes,
            "saillance": saillance.score,
            "composantes_saillance": saillance.composantes,
        })

    return items
