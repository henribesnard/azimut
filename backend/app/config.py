from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://azimut:azimut_dev@localhost:5432/azimut"
    cors_origins: list[str] = ["http://localhost:5173"]

    # Sources open data
    an_data_base_url: str = "https://data.assemblee-nationale.fr"
    senat_data_base_url: str = "https://data.senat.fr"
    geo_api_url: str = "https://geo.api.gouv.fr"

    # Méthodologie (§7) — paramètres de calcul
    methodo_version: str = "1.0.0"
    cohesion_threshold_tau: float = 0.5

    # Pondérations saillance (§7.7)
    saillance_beta_serre: float = 0.30
    saillance_beta_structurant: float = 0.25
    saillance_beta_couverture: float = 0.20
    saillance_beta_fraicheur: float = 0.25

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
