"""Synchronisation du référentiel élus/groupes — §5.2."""

import json
import logging
from datetime import date

import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.ingestion.base import BaseConnector
from app.ingestion.parsers.an_acteur import ParsedActeur, parse_an_acteur
from app.ingestion.parsers.an_organe import ParsedOrgane, parse_an_organe
from app.models.referentiel import (
    Chambre,
    Elu,
    GroupePolitique,
    Legislature,
    TypeElu,
)

logger = logging.getLogger(__name__)


class ReferentielANConnector(BaseConnector):
    """Synchronisation des acteurs et organes de l'Assemblée nationale."""

    def __init__(self, legislature: int = 17):
        self.legislature = legislature

    @property
    def name(self) -> str:
        return f"Référentiel-AN-L{self.legislature}"

    def acquire(self) -> bytes | None:
        url = f"{settings.an_data_base_url}/static/openData/legislature/{self.legislature}/json/acteurs.json"
        try:
            resp = httpx.get(url, timeout=60.0, follow_redirects=True)
            resp.raise_for_status()
            return resp.content
        except httpx.HTTPError as e:
            logger.error(f"Erreur d'acquisition référentiel AN : {e}")
            return None

    def parse(self, raw: bytes) -> list[ParsedActeur]:
        data = json.loads(raw)
        acteurs_container = data.get("acteurs", {})
        acteur_list = acteurs_container.get("acteur", [])
        if isinstance(acteur_list, dict):
            acteur_list = [acteur_list]

        results = []
        for item in acteur_list:
            parsed = parse_an_acteur(item)
            if parsed:
                results.append(parsed)
        return results

    def normalize(self, records: list[ParsedActeur]) -> list[ParsedActeur]:
        return records

    def load(self, records: list[ParsedActeur], content_hash: str, db: Session) -> int:
        # S'assurer que la législature existe
        leg = db.query(Legislature).filter(Legislature.numero == self.legislature).first()
        if not leg:
            leg = Legislature(
                numero=self.legislature,
                date_debut=date(2024, 7, 18),
            )
            db.add(leg)
            db.flush()

        count = 0
        for acteur in records:
            source_uid = f"an:{acteur.uid}"
            existing = db.query(Elu).filter(Elu.source_uid == source_uid).first()
            if existing:
                continue

            elu = Elu(
                type=TypeElu.DEPUTE,
                nom=acteur.nom,
                prenom=acteur.prenom,
                source_uid=source_uid,
                actif=True,
            )
            db.add(elu)
            count += 1

        db.commit()
        return count

    def trigger_downstream(self, records: list, db: Session) -> None:
        pass
