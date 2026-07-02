"""Résolution géographique lat/lng → circonscription.

Pour le MVP, on utilise l'API geo.api.gouv.fr pour résoudre les coordonnées
en code commune, puis on cherche la circonscription correspondante en base.
"""

import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.models.referentiel import Circonscription


async def resolve_circonscription(
    lat: float, lng: float, db: Session
) -> Circonscription | None:
    """Résout des coordonnées GPS en circonscription législative.

    1. Appelle geo.api.gouv.fr pour obtenir le code commune
    2. Cherche la circonscription en base par code_insee ou département
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{settings.geo_api_url}/communes",
                params={"lat": lat, "lon": lng, "fields": "code,codeDepartement", "limit": 1},
                timeout=5.0,
            )
            resp.raise_for_status()
            data = resp.json()
    except (httpx.HTTPError, ValueError):
        return None

    if not data:
        return None

    commune = data[0]
    dept = commune.get("codeDepartement", "")

    # Chercher la circonscription par département (simplification MVP)
    circo = (
        db.query(Circonscription)
        .filter(Circonscription.departement == dept)
        .first()
    )
    return circo
