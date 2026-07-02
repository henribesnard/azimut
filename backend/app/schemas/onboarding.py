from uuid import UUID

from pydantic import BaseModel


class AxeCoefficient(BaseModel):
    axe_libelle: str
    coefficient: float


class EnjeuResponse(BaseModel):
    id: UUID
    position_texte: str
    ordre: int
    set_version: str
    coefficients: list[AxeCoefficient]


class EnjeuListResponse(BaseModel):
    set_version: str
    enjeux: list[EnjeuResponse]
