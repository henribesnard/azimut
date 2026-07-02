from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CompteCreate(BaseModel):
    circonscription_id: UUID | None = None
    consentements: dict | None = None


class CompteResponse(BaseModel):
    id: UUID
    date_creation: datetime
    circonscription_id: UUID | None

    model_config = {"from_attributes": True}


class SuiviCreate(BaseModel):
    elu_id: UUID


class SuiviResponse(BaseModel):
    compte_id: UUID
    elu_id: UUID
    date: datetime

    model_config = {"from_attributes": True}


class ActionCreate(BaseModel):
    type: str
    elu_id: UUID | None = None
    theme_id: UUID | None = None


class ActionResponse(BaseModel):
    id: UUID
    type: str
    date: datetime

    model_config = {"from_attributes": True}
