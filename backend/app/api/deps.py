from fastapi import Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db


def get_pagination(
    offset: int = Query(0, ge=0, description="Nombre d'éléments à sauter"),
    limit: int = Query(20, ge=1, le=100, description="Nombre d'éléments à retourner"),
) -> tuple[int, int]:
    return offset, limit
