from datetime import date
from uuid import UUID

from pydantic import BaseModel


class GroupeMinimal(BaseModel):
    id: UUID
    code: str
    libelle: str
    couleur_hex: str

    model_config = {"from_attributes": True}


class CirconscriptionMinimal(BaseModel):
    id: UUID
    type: str
    libelle: str
    departement: str

    model_config = {"from_attributes": True}


class MandatSchema(BaseModel):
    id: UUID
    groupe: GroupeMinimal
    circonscription: CirconscriptionMinimal
    date_debut: date
    date_fin: date | None

    model_config = {"from_attributes": True}


class EluStatsSchema(BaseModel):
    n_scrutins_eligibles: int
    participation: float
    loyaute: float

    model_config = {"from_attributes": True}


class EluListItem(BaseModel):
    id: UUID
    type: str
    nom: str
    prenom: str
    photo_url: str | None
    groupe: GroupeMinimal | None = None
    circonscription: CirconscriptionMinimal | None = None

    model_config = {"from_attributes": True}


class EluDetailResponse(BaseModel):
    id: UUID
    type: str
    nom: str
    prenom: str
    photo_url: str | None
    actif: bool
    mandat_actuel: MandatSchema | None = None
    stats: EluStatsSchema | None = None

    model_config = {"from_attributes": True}


class CirconscriptionResolveResponse(BaseModel):
    circonscription: CirconscriptionMinimal
    elus: list[EluListItem]
