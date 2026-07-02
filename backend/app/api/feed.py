from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.schemas.feed import FeedItem, FeedResponse
from app.services.feed_selection import get_feed_candidates

router = APIRouter(prefix="/feed", tags=["Fil hebdo"])


@router.get("", response_model=FeedResponse)
def get_feed(
    circo: UUID | None = None,
    since: date | None = None,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    candidates = get_feed_candidates(db, limit=limit, since=since)

    items = [FeedItem(**c) for c in candidates]

    return FeedResponse(
        items=items,
        methodo_version=settings.methodo_version,
    )
