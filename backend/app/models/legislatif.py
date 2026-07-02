import enum
import uuid
from datetime import date

from sqlalchemy import Enum as SAEnum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, new_uuid
from app.models.referentiel import Chambre


class Resultat(enum.Enum):
    ADOPTE = "adopte"
    REJETE = "rejete"


class Position(enum.Enum):
    POUR = "pour"
    CONTRE = "contre"
    ABSTENTION = "abstention"
    NON_VOTANT = "non_votant"


class Scrutin(Base, TimestampMixin):
    __tablename__ = "scrutin"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    chambre: Mapped[Chambre]
    numero: Mapped[int]
    date: Mapped[date]
    objet_brut: Mapped[str] = mapped_column(Text)
    type_scrutin: Mapped[str] = mapped_column(String(20))  # "public" | "autre"
    nominatif: Mapped[bool] = mapped_column(default=True)
    resultat: Mapped[Resultat]
    n_pour: Mapped[int]
    n_contre: Mapped[int]
    n_abstention: Mapped[int]
    n_non_votant: Mapped[int] = mapped_column(default=0)
    source_url: Mapped[str | None] = mapped_column(String(500), default=None)
    source_hash: Mapped[str | None] = mapped_column(String(64), default=None)
    dossier_url: Mapped[str | None] = mapped_column(String(500), default=None)

    __table_args__ = (
        UniqueConstraint("chambre", "numero", name="uq_scrutin_chambre_numero"),
    )


class VoteNominatif(Base):
    __tablename__ = "vote_nominatif"

    scrutin_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("scrutin.id"), primary_key=True
    )
    elu_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("elu.id"), primary_key=True
    )
    position: Mapped[Position] = mapped_column(SAEnum(Position, name="voteposition"))
    par_delegation: Mapped[bool] = mapped_column(default=False)

    scrutin: Mapped["Scrutin"] = relationship()
    elu: Mapped["Elu"] = relationship()
