"""Initial schema — modèle de données complet Azimut MVP

Revision ID: 001
Revises:
Create Date: 2025-01-01 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- Référentiel ---
    op.create_table(
        "legislature",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("numero", sa.Integer(), nullable=False),
        sa.Column("date_debut", sa.Date(), nullable=False),
        sa.Column("date_fin", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("numero"),
    )

    op.execute("CREATE TYPE chambre AS ENUM ('AN', 'SENAT')")
    chambre_enum = postgresql.ENUM("AN", "SENAT", name="chambre", create_type=False)

    op.create_table(
        "groupe_politique",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=10), nullable=False),
        sa.Column("libelle", sa.String(length=200), nullable=False),
        sa.Column("couleur_hex", sa.String(length=7), nullable=False),
        sa.Column("chambre", chambre_enum, nullable=False),
        sa.Column("legislature_id", sa.Integer(), nullable=False),
        sa.Column("source_uid", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["legislature_id"], ["legislature.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_uid"),
    )

    op.execute("CREATE TYPE typecirconscription AS ENUM ('LEGISLATIVE', 'SENATORIALE', 'COMMUNALE')")
    type_circo_enum = postgresql.ENUM("LEGISLATIVE", "SENATORIALE", "COMMUNALE", name="typecirconscription", create_type=False)

    op.create_table(
        "circonscription",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("type", type_circo_enum, nullable=False),
        sa.Column("libelle", sa.String(length=200), nullable=False),
        sa.Column("departement", sa.String(length=3), nullable=False),
        sa.Column("code_insee", sa.String(length=10), nullable=True),
        sa.Column("contour", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.execute("CREATE TYPE typeelu AS ENUM ('DEPUTE', 'SENATEUR', 'MAIRE', 'CONSEILLER')")
    type_elu_enum = postgresql.ENUM("DEPUTE", "SENATEUR", "MAIRE", "CONSEILLER", name="typeelu", create_type=False)

    op.create_table(
        "elu",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("type", type_elu_enum, nullable=False),
        sa.Column("nom", sa.String(length=100), nullable=False),
        sa.Column("prenom", sa.String(length=100), nullable=False),
        sa.Column("photo_url", sa.String(length=500), nullable=True),
        sa.Column("actif", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("source_uid", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_uid"),
    )

    op.create_table(
        "mandat",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("elu_id", sa.Uuid(), nullable=False),
        sa.Column("circonscription_id", sa.Uuid(), nullable=False),
        sa.Column("groupe_id", sa.Uuid(), nullable=False),
        sa.Column("date_debut", sa.Date(), nullable=False),
        sa.Column("date_fin", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["elu_id"], ["elu.id"]),
        sa.ForeignKeyConstraint(["circonscription_id"], ["circonscription.id"]),
        sa.ForeignKeyConstraint(["groupe_id"], ["groupe_politique.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    # --- Législatif ---
    op.execute("CREATE TYPE resultat AS ENUM ('ADOPTE', 'REJETE')")
    resultat_enum = postgresql.ENUM("ADOPTE", "REJETE", name="resultat", create_type=False)

    op.create_table(
        "scrutin",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("chambre", chambre_enum, nullable=False),
        sa.Column("numero", sa.Integer(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("objet_brut", sa.Text(), nullable=False),
        sa.Column("type_scrutin", sa.String(length=20), nullable=False),
        sa.Column("nominatif", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("resultat", resultat_enum, nullable=False),
        sa.Column("n_pour", sa.Integer(), nullable=False),
        sa.Column("n_contre", sa.Integer(), nullable=False),
        sa.Column("n_abstention", sa.Integer(), nullable=False),
        sa.Column("n_non_votant", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("source_url", sa.String(length=500), nullable=True),
        sa.Column("source_hash", sa.String(length=64), nullable=True),
        sa.Column("dossier_url", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("chambre", "numero", name="uq_scrutin_chambre_numero"),
    )

    op.execute("CREATE TYPE voteposition AS ENUM ('POUR', 'CONTRE', 'ABSTENTION', 'NON_VOTANT')")
    position_enum = postgresql.ENUM("POUR", "CONTRE", "ABSTENTION", "NON_VOTANT", name="voteposition", create_type=False)

    op.create_table(
        "vote_nominatif",
        sa.Column("scrutin_id", sa.Uuid(), nullable=False),
        sa.Column("elu_id", sa.Uuid(), nullable=False),
        sa.Column("position", position_enum, nullable=False),
        sa.Column("par_delegation", sa.Boolean(), nullable=False, server_default="false"),
        sa.ForeignKeyConstraint(["scrutin_id"], ["scrutin.id"]),
        sa.ForeignKeyConstraint(["elu_id"], ["elu.id"]),
        sa.PrimaryKeyConstraint("scrutin_id", "elu_id"),
    )

    # --- Éditorial ---
    op.create_table(
        "axe",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("libelle", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("libelle"),
    )

    op.create_table(
        "theme",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("libelle", sa.String(length=100), nullable=False),
        sa.Column("icone", sa.String(length=50), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("libelle"),
    )

    op.create_table(
        "vote_card",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("scrutin_id", sa.Uuid(), nullable=False),
        sa.Column("titre_reformule", sa.String(length=300), nullable=False),
        sa.Column("resume_clair", sa.Text(), nullable=False),
        sa.Column("ce_que_ca_change", sa.Text(), nullable=False),
        sa.Column("statut", sa.String(length=20), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("auteur_id", sa.String(length=100), nullable=True),
        sa.Column("relecteur_id", sa.String(length=100), nullable=True),
        sa.Column("date_publication", sa.DateTime(), nullable=True),
        sa.Column("methodo_version", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["scrutin_id"], ["scrutin.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("scrutin_id"),
    )

    op.create_table(
        "argument",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("vote_card_id", sa.Uuid(), nullable=False),
        sa.Column("sens", sa.String(length=10), nullable=False),
        sa.Column("texte", sa.Text(), nullable=False),
        sa.Column("source_url", sa.String(length=500), nullable=True),
        sa.Column("ordre", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["vote_card_id"], ["vote_card.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "vote_theme",
        sa.Column("vote_card_id", sa.Uuid(), nullable=False),
        sa.Column("theme_id", sa.Uuid(), nullable=False),
        sa.Column("poids", sa.Float(), nullable=False, server_default="1.0"),
        sa.ForeignKeyConstraint(["vote_card_id"], ["vote_card.id"]),
        sa.ForeignKeyConstraint(["theme_id"], ["theme.id"]),
        sa.PrimaryKeyConstraint("vote_card_id", "theme_id"),
    )

    # --- Onboarding ---
    op.create_table(
        "enjeu",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("position_texte", sa.Text(), nullable=False),
        sa.Column("ordre", sa.Integer(), nullable=False),
        sa.Column("set_version", sa.String(length=20), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "enjeu_axe",
        sa.Column("enjeu_id", sa.Uuid(), nullable=False),
        sa.Column("axe_id", sa.Uuid(), nullable=False),
        sa.Column("coefficient", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(["enjeu_id"], ["enjeu.id"]),
        sa.ForeignKeyConstraint(["axe_id"], ["axe.id"]),
        sa.PrimaryKeyConstraint("enjeu_id", "axe_id"),
    )

    # --- Agrégats ---
    op.create_table(
        "groupe_position_scrutin",
        sa.Column("scrutin_id", sa.Uuid(), nullable=False),
        sa.Column("groupe_id", sa.Uuid(), nullable=False),
        sa.Column("n_pour", sa.Integer(), nullable=False),
        sa.Column("n_contre", sa.Integer(), nullable=False),
        sa.Column("n_abstention", sa.Integer(), nullable=False),
        sa.Column("n_present", sa.Integer(), nullable=False),
        sa.Column("position_signee", sa.Float(), nullable=False),
        sa.Column("cohesion", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(["scrutin_id"], ["scrutin.id"]),
        sa.ForeignKeyConstraint(["groupe_id"], ["groupe_politique.id"]),
        sa.PrimaryKeyConstraint("scrutin_id", "groupe_id"),
    )

    op.create_table(
        "elu_stats",
        sa.Column("elu_id", sa.Uuid(), nullable=False),
        sa.Column("legislature_id", sa.Integer(), nullable=False),
        sa.Column("n_scrutins_eligibles", sa.Integer(), nullable=False),
        sa.Column("participation", sa.Float(), nullable=False),
        sa.Column("loyaute", sa.Float(), nullable=False),
        sa.Column("date_calcul", sa.DateTime(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["elu_id"], ["elu.id"]),
        sa.ForeignKeyConstraint(["legislature_id"], ["legislature.id"]),
        sa.PrimaryKeyConstraint("elu_id", "legislature_id"),
    )

    op.create_table(
        "scrutin_saillance",
        sa.Column("scrutin_id", sa.Uuid(), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("composantes", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("methodo_version", sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(["scrutin_id"], ["scrutin.id"]),
        sa.PrimaryKeyConstraint("scrutin_id"),
    )

    # --- Utilisateur ---
    op.create_table(
        "compte",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("date_creation", sa.DateTime(), nullable=False),
        sa.Column("circonscription_id", sa.Uuid(), nullable=True),
        sa.Column("consentements", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["circonscription_id"], ["circonscription.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "suivi",
        sa.Column("compte_id", sa.Uuid(), nullable=False),
        sa.Column("elu_id", sa.Uuid(), nullable=False),
        sa.Column("date", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["compte_id"], ["compte.id"]),
        sa.ForeignKeyConstraint(["elu_id"], ["elu.id"]),
        sa.PrimaryKeyConstraint("compte_id", "elu_id"),
    )

    op.create_table(
        "action",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("compte_id", sa.Uuid(), nullable=False),
        sa.Column("type", sa.String(length=50), nullable=False),
        sa.Column("elu_id", sa.Uuid(), nullable=True),
        sa.Column("theme_id", sa.Uuid(), nullable=True),
        sa.Column("date", sa.DateTime(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["compte_id"], ["compte.id"]),
        sa.ForeignKeyConstraint(["elu_id"], ["elu.id"]),
        sa.ForeignKeyConstraint(["theme_id"], ["theme.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("action")
    op.drop_table("suivi")
    op.drop_table("compte")
    op.drop_table("scrutin_saillance")
    op.drop_table("elu_stats")
    op.drop_table("groupe_position_scrutin")
    op.drop_table("enjeu_axe")
    op.drop_table("enjeu")
    op.drop_table("vote_theme")
    op.drop_table("argument")
    op.drop_table("vote_card")
    op.drop_table("theme")
    op.drop_table("axe")
    op.drop_table("vote_nominatif")
    op.drop_table("scrutin")
    op.drop_table("mandat")
    op.drop_table("elu")
    op.drop_table("circonscription")
    op.drop_table("groupe_politique")
    op.drop_table("legislature")

    for enum_name in ["voteposition", "resultat", "typeelu", "typecirconscription", "chambre"]:
        op.execute(f"DROP TYPE IF EXISTS {enum_name}")
