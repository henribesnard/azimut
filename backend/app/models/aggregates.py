import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class GroupePositionScrutin(Base):
    __tablename__ = "groupe_position_scrutin"

    scrutin_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("scrutin.id"), primary_key=True
    )
    groupe_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("groupe_politique.id"), primary_key=True
    )
    n_pour: Mapped[int]
    n_contre: Mapped[int]
    n_abstention: Mapped[int]
    n_present: Mapped[int]
    position_signee: Mapped[float]  # [-1, 1]
    cohesion: Mapped[float]  # [0, 1]


class EluStats(Base, TimestampMixin):
    __tablename__ = "elu_stats"

    elu_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("elu.id"), primary_key=True
    )
    legislature_id: Mapped[int] = mapped_column(
        ForeignKey("legislature.id"), primary_key=True
    )
    n_scrutins_eligibles: Mapped[int]
    participation: Mapped[float]  # 0-1
    loyaute: Mapped[float]  # 0-1
    date_calcul: Mapped[datetime]


class ScrutinSaillance(Base):
    __tablename__ = "scrutin_saillance"

    scrutin_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("scrutin.id"), primary_key=True
    )
    score: Mapped[float]
    composantes: Mapped[dict] = mapped_column(JSONB)
    methodo_version: Mapped[str] = mapped_column(String(20))
