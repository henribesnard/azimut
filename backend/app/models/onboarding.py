import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, new_uuid


class Enjeu(Base):
    __tablename__ = "enjeu"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    position_texte: Mapped[str] = mapped_column(Text)
    ordre: Mapped[int]
    set_version: Mapped[str] = mapped_column(String(20))

    axes: Mapped[list["EnjeuAxe"]] = relationship(back_populates="enjeu")


class EnjeuAxe(Base):
    __tablename__ = "enjeu_axe"

    enjeu_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("enjeu.id"), primary_key=True
    )
    axe_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("axe.id"), primary_key=True
    )
    coefficient: Mapped[float]  # [-1, 1]

    enjeu: Mapped["Enjeu"] = relationship(back_populates="axes")
    axe: Mapped["Axe"] = relationship()


from app.models.editorial import Axe  # noqa: E402, F401
