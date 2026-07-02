import enum
import uuid
from datetime import date

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, new_uuid


class Chambre(enum.Enum):
    AN = "assemblee_nationale"
    SENAT = "senat"


class TypeElu(enum.Enum):
    DEPUTE = "depute"
    SENATEUR = "senateur"
    MAIRE = "maire"
    CONSEILLER = "conseiller"


class TypeCirconscription(enum.Enum):
    LEGISLATIVE = "legislative"
    SENATORIALE = "senatoriale"
    COMMUNALE = "communale"


class Legislature(Base, TimestampMixin):
    __tablename__ = "legislature"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    numero: Mapped[int] = mapped_column(unique=True)
    date_debut: Mapped[date]
    date_fin: Mapped[date | None] = mapped_column(default=None)

    groupes: Mapped[list["GroupePolitique"]] = relationship(back_populates="legislature")


class GroupePolitique(Base, TimestampMixin):
    __tablename__ = "groupe_politique"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    code: Mapped[str] = mapped_column(String(10))
    libelle: Mapped[str] = mapped_column(String(200))
    couleur_hex: Mapped[str] = mapped_column(String(7))
    chambre: Mapped[Chambre]
    legislature_id: Mapped[int] = mapped_column(ForeignKey("legislature.id"))
    source_uid: Mapped[str | None] = mapped_column(String(50), unique=True, default=None)

    legislature: Mapped["Legislature"] = relationship(back_populates="groupes")


class Circonscription(Base, TimestampMixin):
    __tablename__ = "circonscription"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    type: Mapped[TypeCirconscription]
    libelle: Mapped[str] = mapped_column(String(200))
    departement: Mapped[str] = mapped_column(String(3))
    code_insee: Mapped[str | None] = mapped_column(String(10), default=None)
    contour: Mapped[str | None] = mapped_column(Text, default=None)


class Elu(Base, TimestampMixin):
    __tablename__ = "elu"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    type: Mapped[TypeElu]
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    photo_url: Mapped[str | None] = mapped_column(String(500), default=None)
    actif: Mapped[bool] = mapped_column(default=True)
    source_uid: Mapped[str | None] = mapped_column(String(50), unique=True, default=None)

    mandats: Mapped[list["Mandat"]] = relationship(back_populates="elu")


class Mandat(Base, TimestampMixin):
    __tablename__ = "mandat"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_uuid)
    elu_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("elu.id"))
    circonscription_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("circonscription.id"))
    groupe_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("groupe_politique.id"))
    date_debut: Mapped[date]
    date_fin: Mapped[date | None] = mapped_column(default=None)

    elu: Mapped["Elu"] = relationship(back_populates="mandats")
    circonscription: Mapped["Circonscription"] = relationship()
    groupe: Mapped["GroupePolitique"] = relationship()
