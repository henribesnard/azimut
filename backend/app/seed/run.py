"""Point d'entrée pour le seeding de la base de données.

Usage:
    python -m app.seed.run          # seed référentiel + éditorial uniquement
    python -m app.seed.run --demo   # + données de démonstration
"""

import argparse
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(levelname)s [%(name)s] %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Seed de la base Azimut")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Inclure les données de démonstration (mock du frontend)",
    )
    args = parser.parse_args()

    from app.database import SessionLocal
    from app.seed import seed_editorial, seed_referentiel

    db = SessionLocal()
    try:
        logger.info("=== Seed référentiel ===")
        seed_referentiel.run(db)

        logger.info("=== Seed éditorial (enjeux) ===")
        seed_editorial.run(db)

        if args.demo:
            from app.seed import seed_demo

            logger.info("=== Seed données de démonstration ===")
            seed_demo.run(db)

        db.commit()
        logger.info("=== Seed terminé avec succès ===")

    except Exception:
        db.rollback()
        logger.exception("Erreur lors du seed")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
