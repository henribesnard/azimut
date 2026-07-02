"""Connecteur d'ingestion pour le Sénat — §5.2."""

import json
import logging
from datetime import date

import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.ingestion.base import BaseConnector
from app.ingestion.parsers.senat_scrutin import ParsedSenatScrutin, parse_senat_scrutin
from app.ingestion.reconciliation import resolve_elu_id
from app.models.legislatif import Position, Resultat, Scrutin, VoteNominatif
from app.models.referentiel import Chambre
from app.services.aggregation import recompute_groupe_positions
from app.services.saillance import recompute_saillance

logger = logging.getLogger(__name__)


class SenatConnector(BaseConnector):
    """Ingestion des scrutins publics du Sénat."""

    @property
    def name(self) -> str:
        return "Sénat"

    def acquire(self) -> bytes | None:
        url = f"{settings.senat_data_base_url}/data/scrutins/scrutins.json"
        try:
            resp = httpx.get(url, timeout=60.0, follow_redirects=True)
            resp.raise_for_status()
            return resp.content
        except httpx.HTTPError as e:
            logger.error(f"Erreur d'acquisition Sénat : {e}")
            return None

    def parse(self, raw: bytes) -> list[ParsedSenatScrutin]:
        data = json.loads(raw)
        scrutins_list = data if isinstance(data, list) else data.get("scrutins", [])

        results = []
        for item in scrutins_list:
            parsed = parse_senat_scrutin(item)
            if parsed:
                results.append(parsed)
        return results

    def normalize(self, records: list[ParsedSenatScrutin]) -> list[ParsedSenatScrutin]:
        return records

    def load(self, records: list[ParsedSenatScrutin], content_hash: str, db: Session) -> int:
        count = 0

        for parsed in records:
            existing = (
                db.query(Scrutin)
                .filter(
                    Scrutin.chambre == Chambre.SENAT,
                    Scrutin.numero == parsed.numero,
                )
                .first()
            )
            if existing:
                continue

            try:
                scrutin_date = date.fromisoformat(parsed.date)
            except ValueError:
                logger.warning(f"Date invalide pour scrutin Sénat #{parsed.numero} : {parsed.date}")
                continue

            resultat = Resultat.ADOPTE if parsed.resultat == "adopte" else Resultat.REJETE

            scrutin = Scrutin(
                chambre=Chambre.SENAT,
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

            position_map = {
                "pour": Position.POUR,
                "contre": Position.CONTRE,
                "abstention": Position.ABSTENTION,
                "non_votant": Position.NON_VOTANT,
            }

            for vote in parsed.votes:
                source_uid = f"senat:{vote.senateur_ref}"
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
                )
                db.merge(vn)

            count += 1

        db.commit()
        return count

    def trigger_downstream(self, records: list[ParsedSenatScrutin], db: Session) -> None:
        for parsed in records:
            scrutin = (
                db.query(Scrutin)
                .filter(
                    Scrutin.chambre == Chambre.SENAT,
                    Scrutin.numero == parsed.numero,
                )
                .first()
            )
            if scrutin:
                recompute_groupe_positions(scrutin.id, db)
                recompute_saillance(scrutin.id, db)

        db.commit()
