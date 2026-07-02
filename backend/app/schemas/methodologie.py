from pydantic import BaseModel


class SaillanceCoefficients(BaseModel):
    beta_serre: float
    beta_structurant: float
    beta_couverture: float
    beta_fraicheur: float


class MethodologieResponse(BaseModel):
    methodo_version: str
    cohesion_threshold_tau: float
    saillance: SaillanceCoefficients
    formules: dict
