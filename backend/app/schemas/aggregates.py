from datetime import date
from uuid import UUID

from pydantic import BaseModel


class GroupePositionScrutinSchema(BaseModel):
    scrutin_id: UUID
    scrutin_date: date
    n_pour: int
    n_contre: int
    n_abstention: int
    n_present: int
    position_signee: float
    cohesion: float

    model_config = {"from_attributes": True}


class GroupePositionsResponse(BaseModel):
    groupe_id: UUID
    groupe_code: str
    positions: list[GroupePositionScrutinSchema]
