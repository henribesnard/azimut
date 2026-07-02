from datetime import date
from uuid import UUID

from pydantic import BaseModel


class ScrutinMinimal(BaseModel):
    id: UUID
    chambre: str
    numero: int
    date: date
    resultat: str
    n_pour: int
    n_contre: int
    n_abstention: int

    model_config = {"from_attributes": True}


class VoteNominatifResponse(BaseModel):
    scrutin_id: UUID
    elu_id: UUID
    position: str
    par_delegation: bool

    model_config = {"from_attributes": True}
