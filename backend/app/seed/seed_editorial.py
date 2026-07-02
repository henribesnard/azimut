"""Seed des enjeux d'onboarding et de leurs coefficients axiologiques."""

import logging

from sqlalchemy.orm import Session

from app.models.editorial import Axe
from app.models.onboarding import Enjeu, EnjeuAxe

logger = logging.getLogger(__name__)

# Les 8 enjeux correspondent aux ISSUES du frontend (data.js)
ENJEUX = [
    {
        "ordre": 1,
        "position_texte": "L\u2019État devrait pouvoir plafonner les loyers dans les villes où se loger devient trop cher.",
        "theme": "Logement",
        # Coefficients par axe : comment répondre "pour" pousse chaque axe
        "coefficients": {
            "Économie": -0.3,
            "Social": 0.8,
            "Écologie": 0.0,
            "Sécurité": 0.0,
            "Europe": 0.0,
            "Société": 0.2,
        },
    },
    {
        "ordre": 2,
        "position_texte": "Mieux vaut accélérer la sortie des énergies fossiles, même si cela coûte cher à court terme.",
        "theme": "Climat",
        "coefficients": {
            "Économie": -0.4,
            "Social": 0.0,
            "Écologie": 1.0,
            "Sécurité": 0.0,
            "Europe": 0.2,
            "Société": 0.0,
        },
    },
    {
        "ordre": 3,
        "position_texte": "Les très grands patrimoines devraient être davantage taxés que les revenus du travail.",
        "theme": "Économie",
        "coefficients": {
            "Économie": -0.8,
            "Social": 0.6,
            "Écologie": 0.0,
            "Sécurité": 0.0,
            "Europe": 0.0,
            "Société": 0.3,
        },
    },
    {
        "ordre": 4,
        "position_texte": "Pour plus de sécurité, on peut accepter davantage de caméras et de contrôles dans l\u2019espace public.",
        "theme": "Sécurité",
        "coefficients": {
            "Économie": 0.0,
            "Social": -0.3,
            "Écologie": 0.0,
            "Sécurité": 0.9,
            "Europe": 0.0,
            "Société": -0.4,
        },
    },
    {
        "ordre": 5,
        "position_texte": "La France gagnerait à décider davantage de choses en commun avec ses voisins européens.",
        "theme": "Europe",
        "coefficients": {
            "Économie": 0.0,
            "Social": 0.0,
            "Écologie": 0.0,
            "Sécurité": -0.2,
            "Europe": 0.9,
            "Société": 0.2,
        },
    },
    {
        "ordre": 6,
        "position_texte": "Les mêmes droits familiaux doivent s\u2019appliquer à tous les couples, sans distinction.",
        "theme": "Société",
        "coefficients": {
            "Économie": 0.0,
            "Social": 0.3,
            "Écologie": 0.0,
            "Sécurité": 0.0,
            "Europe": 0.0,
            "Société": 1.0,
        },
    },
    {
        "ordre": 7,
        "position_texte": "Certains services de base (cantine, transports) devraient être gratuits, financés par l\u2019impôt.",
        "theme": "Pouvoir d'achat",
        "coefficients": {
            "Économie": -0.5,
            "Social": 0.9,
            "Écologie": 0.0,
            "Sécurité": 0.0,
            "Europe": 0.0,
            "Société": 0.3,
        },
    },
    {
        "ordre": 8,
        "position_texte": "On devrait faciliter l\u2019installation d\u2019éoliennes et de panneaux, même près des villages.",
        "theme": "Écologie",
        "coefficients": {
            "Économie": 0.0,
            "Social": 0.0,
            "Écologie": 0.9,
            "Sécurité": 0.0,
            "Europe": 0.0,
            "Société": -0.2,
        },
    },
]

SET_VERSION = "1.0"


def run(db: Session):
    """Insère les enjeux d'onboarding avec leurs coefficients."""
    # Charger les axes
    axes = {a.libelle: a for a in db.query(Axe).all()}
    if not axes:
        logger.warning("Aucun axe trouvé — exécutez seed_referentiel d'abord")
        return

    existing = db.query(Enjeu).filter(Enjeu.set_version == SET_VERSION).count()
    if existing > 0:
        logger.info(f"Enjeux v{SET_VERSION} déjà présents ({existing}), skip")
        return

    for e_data in ENJEUX:
        enjeu = Enjeu(
            position_texte=e_data["position_texte"],
            ordre=e_data["ordre"],
            set_version=SET_VERSION,
        )
        db.add(enjeu)
        db.flush()

        for axe_libelle, coeff in e_data["coefficients"].items():
            if coeff == 0.0:
                continue
            axe = axes.get(axe_libelle)
            if axe:
                ea = EnjeuAxe(
                    enjeu_id=enjeu.id,
                    axe_id=axe.id,
                    coefficient=coeff,
                )
                db.add(ea)

    db.flush()
    logger.info(f"{len(ENJEUX)} enjeux créés avec coefficients (v{SET_VERSION})")
