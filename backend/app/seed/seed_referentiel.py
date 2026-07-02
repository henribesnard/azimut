"""Seed des données de référentiel : législature, axes, thèmes."""

import logging

from sqlalchemy.orm import Session

from app.models.editorial import Axe, Theme
from app.models.referentiel import Legislature

logger = logging.getLogger(__name__)

AXES = [
    "Économie",
    "Social",
    "Écologie",
    "Sécurité",
    "Europe",
    "Société",
]

THEMES = [
    {"libelle": "Logement", "icone": "home"},
    {"libelle": "Climat", "icone": "leaf"},
    {"libelle": "Santé", "icone": "heart"},
    {"libelle": "Justice", "icone": "scale"},
    {"libelle": "Pouvoir d'achat", "icone": "cart"},
    {"libelle": "Europe", "icone": "globe"},
    {"libelle": "Économie", "icone": "chart"},
    {"libelle": "Sécurité", "icone": "shield"},
    {"libelle": "Société", "icone": "people"},
    {"libelle": "Écologie", "icone": "tree"},
]


def run(db: Session):
    """Insère les données de référentiel de base."""
    from datetime import date

    # Législature 17
    if not db.query(Legislature).filter(Legislature.numero == 17).first():
        leg = Legislature(numero=17, date_debut=date(2024, 7, 18))
        db.add(leg)
        logger.info("Législature 17 créée")

    # Axes
    for libelle in AXES:
        if not db.query(Axe).filter(Axe.libelle == libelle).first():
            db.add(Axe(libelle=libelle))
    logger.info(f"{len(AXES)} axes vérifiés")

    # Thèmes
    for t in THEMES:
        if not db.query(Theme).filter(Theme.libelle == t["libelle"]).first():
            db.add(Theme(libelle=t["libelle"], icone=t["icone"]))
    logger.info(f"{len(THEMES)} thèmes vérifiés")

    db.flush()
