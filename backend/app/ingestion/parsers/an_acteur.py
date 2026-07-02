"""Parser pour les acteurs (députés) de l'Assemblée nationale."""

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ParsedActeur:
    uid: str
    nom: str
    prenom: str
    date_naissance: str | None = None
    profession: str | None = None


@dataclass
class ParsedMandatAN:
    acteur_uid: str
    organe_ref: str  # Référence du groupe
    date_debut: str
    date_fin: str | None = None
    legislature: int | None = None
    circonscription: str | None = None


def parse_an_acteur(data: dict) -> ParsedActeur | None:
    """Parse un acteur AN au format JSON."""
    try:
        acteur = data.get("acteur", data)
        uid = acteur.get("uid", {})
        if isinstance(uid, dict):
            uid = uid.get("#text", "")

        etat_civil = acteur.get("etatCivil", {}).get("ident", {})
        nom = etat_civil.get("nom", "")
        prenom = etat_civil.get("prenom", "")

        return ParsedActeur(uid=str(uid), nom=nom, prenom=prenom)

    except Exception as e:
        logger.warning(f"Erreur de parsing acteur AN : {e}")
        return None
