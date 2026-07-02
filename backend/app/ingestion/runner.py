"""Orchestrateur des jobs d'ingestion — §10."""

import logging
import sys

from app.database import SessionLocal
from app.ingestion.assemblee_nationale import AssembleeNationaleConnector
from app.ingestion.referentiel import ReferentielANConnector
from app.ingestion.senat import SenatConnector

logging.basicConfig(level=logging.INFO, format="%(levelname)s [%(name)s] %(message)s")
logger = logging.getLogger(__name__)


def run_ingestion(source: str = "all", legislature: int = 17):
    """Lance l'ingestion pour une source donnée."""
    db = SessionLocal()
    try:
        if source in ("all", "referentiel"):
            logger.info("=== Ingestion référentiel AN ===")
            connector = ReferentielANConnector(legislature=legislature)
            result = connector.run(db)
            logger.info(f"Référentiel AN : {result}")

        if source in ("all", "an"):
            logger.info("=== Ingestion scrutins AN ===")
            connector = AssembleeNationaleConnector(legislature=legislature)
            result = connector.run(db)
            logger.info(f"Scrutins AN : {result}")

        if source in ("all", "senat"):
            logger.info("=== Ingestion scrutins Sénat ===")
            connector = SenatConnector()
            result = connector.run(db)
            logger.info(f"Scrutins Sénat : {result}")

    finally:
        db.close()


if __name__ == "__main__":
    source = sys.argv[1] if len(sys.argv) > 1 else "all"
    legislature = int(sys.argv[2]) if len(sys.argv) > 2 else 17
    run_ingestion(source=source, legislature=legislature)
