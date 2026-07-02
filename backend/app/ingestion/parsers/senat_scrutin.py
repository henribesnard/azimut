"""Parser pour les scrutins du Sénat.

Format source : JSON depuis data.senat.fr
"""

import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ParsedSenatVote:
    senateur_ref: str
    position: str  # "pour" | "contre" | "abstention" | "non_votant"
    groupe_ref: str | None = None


@dataclass
class ParsedSenatScrutin:
    numero: int
    date: str
    objet: str
    resultat: str  # "adopte" | "rejete"
    n_pour: int
    n_contre: int
    n_abstention: int
    n_non_votant: int
    source_url: str | None = None
    votes: list[ParsedSenatVote] = field(default_factory=list)


def parse_senat_scrutin(data: dict) -> ParsedSenatScrutin | None:
    """Parse un scrutin du Sénat au format JSON."""
    try:
        numero = int(data.get("numero", data.get("NumeroScrutin", 0)))
        date_scrutin = data.get("date", data.get("DateScrutin", ""))
        objet = data.get("objet", data.get("Objet", ""))

        # Décompte
        n_pour = int(data.get("nombrePour", data.get("NombrePour", 0)))
        n_contre = int(data.get("nombreContre", data.get("NombreContre", 0)))
        n_abstention = int(data.get("nombreAbstention", data.get("NombreAbstention", 0)))
        n_non_votant = int(data.get("nombreNonVotant", 0))

        # Résultat
        resultat_raw = data.get("resultat", data.get("Resultat", "")).lower()
        resultat = "adopte" if "adopt" in resultat_raw else "rejete"

        parsed = ParsedSenatScrutin(
            numero=numero,
            date=date_scrutin,
            objet=objet,
            resultat=resultat,
            n_pour=n_pour,
            n_contre=n_contre,
            n_abstention=n_abstention,
            n_non_votant=n_non_votant,
        )

        # Votes nominatifs (si disponibles)
        votes_data = data.get("votes", data.get("ListeVotants", []))
        if isinstance(votes_data, list):
            for v in votes_data:
                senateur_ref = v.get("senateurRef", v.get("Matricule", ""))
                position_raw = v.get("position", v.get("SensVote", "")).lower()
                position_map = {
                    "pour": "pour",
                    "contre": "contre",
                    "abstention": "abstention",
                }
                position = position_map.get(position_raw, "non_votant")

                if senateur_ref:
                    parsed.votes.append(
                        ParsedSenatVote(
                            senateur_ref=str(senateur_ref),
                            position=position,
                        )
                    )

        return parsed

    except Exception as e:
        logger.warning(f"Erreur de parsing scrutin Sénat : {e}")
        return None
