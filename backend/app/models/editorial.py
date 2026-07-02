import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, new_uuid


class Axe(Base):
    __tablename__ = "axe"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    libelle: Mapped[str] = mapped_column(String(50), unique=True)


class Theme(Base):
    __tablename__ = "theme"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    libelle: Mapped[str] = mapped_column(String(100), unique=True)
    icone: Mapped[str | None] = mapped_column(String(50), default=None)


class VoteCard(Base, TimestampMixin):
    __tablename__ = "vote_card"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    scrutin_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("scrutin.id"), unique=True
    )
    titre_reformule: Mapped[str] = mapped_column(String(300))
    resume_clair: Mapped[str] = mapped_column(Text)
    ce_que_ca_change: Mapped[str] = mapped_column(Text)
    statut: Mapped[str] = mapped_column(String(20))  # brouillon|en_revue|publie|corrige
    version: Mapped[int] = mapped_column(default=1)
    auteur_id: Mapped[str | None] = mapped_column(String(100), default=None)
    relecteur_id: Mapped[str | None] = mapped_column(String(100), default=None)
    date_publication: Mapped[datetime | None] = mapped_column(default=None)
    methodo_version: Mapped[str] = mapped_column(String(20))

    scrutin: Mapped["Scrutin"] = relationship()
    arguments: Mapped[list["Argument"]] = relationship(
        back_populates="vote_card", order_by="Argument.ordre"
    )
    themes: Mapped[list["VoteTheme"]] = relationship(back_populates="vote_card")


class Argument(Base):
    __tablename__ = "argument"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    vote_card_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vote_card.id"))
    sens: Mapped[str] = mapped_column(String(10))  # "pour" | "contre"
    texte: Mapped[str] = mapped_column(Text)
    source_url: Mapped[str | None] = mapped_column(String(500), default=None)
    ordre: Mapped[int]

    vote_card: Mapped["VoteCard"] = relationship(back_populates="arguments")


class VoteTheme(Base):
    __tablename__ = "vote_theme"

    vote_card_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("vote_card.id"), primary_key=True
    )
    theme_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("theme.id"), primary_key=True
    )
    poids: Mapped[float] = mapped_column(default=1.0)

    vote_card: Mapped["VoteCard"] = relationship(back_populates="themes")
    theme: Mapped["Theme"] = relationship()


# Forward reference for VoteCard.scrutin
from app.models.legislatif import Scrutin  # noqa: E402, F401
