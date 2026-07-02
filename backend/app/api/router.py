from fastapi import APIRouter

from app.api.action import router as action_router
from app.api.circonscriptions import router as circonscriptions_router
from app.api.compte import router as compte_router
from app.api.elus import router as elus_router
from app.api.enjeux import router as enjeux_router
from app.api.feed import router as feed_router
from app.api.groupes import router as groupes_router
from app.api.methodologie import router as methodologie_router
from app.api.suivi import router as suivi_router
from app.api.votes import router as votes_router

api_router = APIRouter()

api_router.include_router(elus_router)
api_router.include_router(votes_router)
api_router.include_router(groupes_router)
api_router.include_router(circonscriptions_router)
api_router.include_router(enjeux_router)
api_router.include_router(feed_router)
api_router.include_router(methodologie_router)
api_router.include_router(compte_router)
api_router.include_router(suivi_router)
api_router.include_router(action_router)
