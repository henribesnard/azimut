"""Réconciliation des identités — §5.2 étape 5.

Rattache les votes nominatifs aux élus via leurs identifiants source (source_uid)
et vérifie le mandat actif à la date du scrutin.
"""

import logging
from datetime import date
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.referentiel import Elu, Mandat

logger = logging.getLogger(__name__)

# Cache local pour éviter les requêtes répétées
_elu_cache: dict[str, UUID | None] = {}


def resolve_elu_id(source_uid: str, db: Session) -> UUID | None:
    """Résout un identifiant source (ex: an:PA12345) vers un elu.id en base."""
    if source_uid in _elu_cache:
        return _elu_cache[source_uid]

    elu = db.query(Elu).filter(Elu.source_uid == source_uid).first()
    elu_id = elu.id if elu else None
    _elu_cache[source_uid] = elu_id

    if elu_id is None:
        logger.debug(f"Élu non trouvé pour source_uid={source_uid}")

    return elu_id


def get_groupe_at_date(elu_id: UUID, scrutin_date: date, db: Session) -> UUID | None:
    """Retourne le groupe_id de l'élu à une date donnée via la table mandat."""
    mandat = (
        db.query(Mandat)
        .filter(
            Mandat.elu_id == elu_id,
            Mandat.date_debut <= scrutin_date,
            (Mandat.date_fin.is_(None) | (Mandat.date_fin >= scrutin_date)),
        )
        .first()
    )
    return mandat.groupe_id if mandat else None


def clear_cache():
    """Vide le cache de réconciliation (utile pour les tests)."""
    _elu_cache.clear()
