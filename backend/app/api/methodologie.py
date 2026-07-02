from fastapi import APIRouter

from app.schemas.methodologie import MethodologieResponse
from app.services.methodologie import get_methodologie

router = APIRouter(prefix="/methodologie", tags=["Méthodologie"])


@router.get("", response_model=MethodologieResponse)
def methodologie():
    return get_methodologie()
