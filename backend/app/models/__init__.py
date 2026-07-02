# Import all models so Alembic can discover them via Base.metadata
from app.models.base import Base
from app.models.referentiel import (
    Chambre,
    Circonscription,
    Elu,
    GroupePolitique,
    Legislature,
    Mandat,
    TypeCirconscription,
    TypeElu,
)
from app.models.legislatif import Position, Resultat, Scrutin, VoteNominatif
from app.models.editorial import Argument, Axe, Theme, VoteCard, VoteTheme
from app.models.onboarding import Enjeu, EnjeuAxe
from app.models.aggregates import EluStats, GroupePositionScrutin, ScrutinSaillance
from app.models.user import Action, Compte, Suivi

__all__ = [
    "Base",
    "Legislature",
    "GroupePolitique",
    "Circonscription",
    "Elu",
    "Mandat",
    "Chambre",
    "TypeElu",
    "TypeCirconscription",
    "Scrutin",
    "VoteNominatif",
    "Position",
    "Resultat",
    "VoteCard",
    "Argument",
    "Theme",
    "VoteTheme",
    "Axe",
    "Enjeu",
    "EnjeuAxe",
    "GroupePositionScrutin",
    "EluStats",
    "ScrutinSaillance",
    "Compte",
    "Suivi",
    "Action",
]
