from datetime import date
from uuid import UUID

from pydantic import BaseModel


class ThemeSchema(BaseModel):
    id: UUID
    libelle: str
    icone: str | None

    model_config = {"from_attributes": True}


class ThemeWithPoids(BaseModel):
    libelle: str
    icone: str | None
    poids: float


class ArgumentSchema(BaseModel):
    texte: str
    source_url: str | None

    model_config = {"from_attributes": True}


class GroupePositionSchema(BaseModel):
    groupe_code: str
    groupe_libelle: str
    groupe_couleur: str
    n_pour: int
    n_contre: int
    n_abstention: int
    n_present: int
    position_signee: float
    cohesion: float
    pour_pct: float  # Pourcentage pour, pour compat frontend


class VoteCardListItem(BaseModel):
    id: UUID
    scrutin_id: UUID
    titre_reformule: str
    date: date
    resultat: str
    themes: list[ThemeWithPoids]
    methodo_version: str

    model_config = {"from_attributes": True}


class VoteDetailResponse(BaseModel):
    id: UUID
    scrutin: "ScrutinMinimal"
    titre_reformule: str
    resume_clair: str
    ce_que_ca_change: str
    themes: list[ThemeWithPoids]
    arguments_pour: list[ArgumentSchema]
    arguments_contre: list[ArgumentSchema]
    groupes: list[GroupePositionSchema]
    source_url: str | None
    methodo_version: str


from app.schemas.legislatif import ScrutinMinimal  # noqa: E402

VoteDetailResponse.model_rebuild()
