"""Connecteur d'ingestion pour l'Assemblée nationale — §5.2."""

import json
import logging
from datetime import date

import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.ingestion.base import BaseConnector
from app.ingestion.parsers.an_scrutin import ParsedScrutin, parse_an_scrutins_list
from app.ingestion.reconciliation import resolve_elu_id
from app.models.legislatif import Position, Resultat, Scrutin, VoteNominatif
from app.models.referentiel import Chambre
from app.services.aggregation import recompute_elu_stats, recompute_groupe_positions
from app.services.saillance import recompute_saillance

logger = logging.getLogger(__name__)


class AssembleeNationaleConnector(BaseConnector):
    """Ingestion des scrutins publics de l'Assemblée nationale."""

    def __init__(self, legislature: int = 17):
        self.legislature = legislature

    @property
    def name(self) -> str:
        return f"AN-L{self.legislature}"

    def acquire(self) -> bytes | None:
        url = f"{settings.an_data_base_url}/static/openData/legislature/{self.legislature}/json/scrutins.json"
        try:
            resp = httpx.get(url, timeout=60.0, follow_redirects=True)
            resp.raise_for_status()
            return resp.content
        except httpx.HTTPError as e:
            logger.error(f"Erreur d'acquisition AN : {e}")
            return None

    def parse(self, raw: bytes) -> list[ParsedScrutin]:
        data = json.loads(raw)
        return parse_an_scrutins_list(data)

    def normalize(self, records: list[ParsedScrutin]) -> list[ParsedScrutin]:
        return records

    def reconcile(self, records: list[ParsedScrutin], db: Session) -> list[ParsedScrutin]:
        return records

    def load(self, records: list[ParsedScrutin], content_hash: str, db: Session) -> int:
        count = 0

        for parsed in records:
            # Vérifier si le scrutin existe déjà (idempotence)
            existing = (
                db.query(Scrutin)
                .filter(
                    Scrutin.chambre == Chambre.AN,
                    Scrutin.numero == parsed.numero,
                )
                .first()
            )
            if existing:
                continue

            try:
                scrutin_date = date.fromisoformat(parsed.date)
            except ValueError:
                logger.warning(f"Date invalide pour scrutin AN #{parsed.numero} : {parsed.date}")
                continue

            resultat = Resultat.ADOPTE if parsed.resultat == "adopte" else Resultat.REJETE

            scrutin = Scrutin(
                chambre=Chambre.AN,
                numero=parsed.numero,
                date=scrutin_date,
                objet_brut=parsed.objet,
                type_scrutin="public",
                nominatif=True,
                resultat=resultat,
                n_pour=parsed.n_pour,
                n_contre=parsed.n_contre,
                n_abstention=parsed.n_abstention,
                n_non_votant=parsed.n_non_votant,
                source_hash=content_hash,
            )
            db.add(scrutin)
            db.flush()

            # Votes nominatifs
            position_map = {
                "pour": Position.POUR,
                "contre": Position.CONTRE,
                "abstention": Position.ABSTENTION,
                "non_votant": Position.NON_VOTANT,
            }

            for vote in parsed.votes:
                source_uid = f"an:{vote.acteur_ref}"
                elu_id = resolve_elu_id(source_uid, db)
                if not elu_id:
                    continue

                position = position_map.get(vote.position)
                if not position:
                    continue

                vn = VoteNominatif(
                    scrutin_id=scrutin.id,
                    elu_id=elu_id,
                    position=position,
                    par_delegation=vote.par_delegation,
                )
                db.merge(vn)

            count += 1

        db.commit()
        return count

    def trigger_downstream(self, records: list[ParsedScrutin], db: Session) -> None:
        """Recalcule les agrégats pour les scrutins nouvellement ingérés."""
        for parsed in records:
            scrutin = (
                db.query(Scrutin)
                .filter(
                    Scrutin.chambre == Chambre.AN,
                    Scrutin.numero == parsed.numero,
                )
                .first()
            )
            if scrutin:
                recompute_groupe_positions(scrutin.id, db)
                recompute_saillance(scrutin.id, db)

        db.commit()
