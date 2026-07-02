from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import Action
from app.schemas.user import ActionCreate, ActionResponse

router = APIRouter(prefix="/action", tags=["Actions"])


@router.post("", response_model=ActionResponse, status_code=201)
def create_action(
    body: ActionCreate,
    compte_id: UUID,
    db: Session = Depends(get_db),
):
    action = Action(
        compte_id=compte_id,
        type=body.type,
        elu_id=body.elu_id,
        theme_id=body.theme_id,
        date=datetime.now(),
    )
    db.add(action)
    db.commit()
    db.refresh(action)
    return action
