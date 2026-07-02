import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, new_uuid


class Compte(Base, TimestampMixin):
    __tablename__ = "compte"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    date_creation: Mapped[datetime]
    circonscription_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("circonscription.id"), default=None
    )
    consentements: Mapped[dict | None] = mapped_column(JSONB, default=None)


class Suivi(Base):
    __tablename__ = "suivi"

    compte_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("compte.id"), primary_key=True
    )
    elu_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("elu.id"), primary_key=True
    )
    date: Mapped[datetime]


class Action(Base, TimestampMixin):
    __tablename__ = "action"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    compte_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("compte.id"))
    type: Mapped[str] = mapped_column(String(50))  # interpellation|petition|consultation
    elu_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("elu.id"), default=None
    )
    theme_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("theme.id"), default=None
    )
    date: Mapped[datetime]
