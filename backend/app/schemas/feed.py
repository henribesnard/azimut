from datetime import date
from uuid import UUID

from pydantic import BaseModel

from app.schemas.editorial import ThemeWithPoids


class FeedItem(BaseModel):
    vote_card_id: UUID
    scrutin_id: UUID
    titre_reformule: str
    date: date
    resultat: str
    themes: list[ThemeWithPoids]
    saillance: float
    composantes_saillance: dict


class FeedResponse(BaseModel):
    items: list[FeedItem]
    methodo_version: str
