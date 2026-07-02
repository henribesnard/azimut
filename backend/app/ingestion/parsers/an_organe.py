"""Parser pour les organes (groupes politiques) de l'Assemblée nationale."""

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ParsedOrgane:
    uid: str
    code: str
    libelle: str
    legislature: int | None = None


def parse_an_organe(data: dict) -> ParsedOrgane | None:
    """Parse un organe AN (groupe politique) au format JSON."""
    try:
        organe = data.get("organe", data)
        uid = organe.get("uid", "")
        libelle = organe.get("libelle", "")
        libelle_abrege = organe.get("libelleAbrege", organe.get("libelleAbrev", ""))
        legislature = organe.get("legislature", None)

        if legislature:
            legislature = int(legislature)

        return ParsedOrgane(
            uid=str(uid),
            code=str(libelle_abrege)[:10],
            libelle=libelle,
            legislature=legislature,
        )

    except Exception as e:
        logger.warning(f"Erreur de parsing organe AN : {e}")
        return None
