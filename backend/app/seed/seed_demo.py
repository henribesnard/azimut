"""Seed de démonstration — reproduit exactement les données mock du frontend (data.js).

Après ce seed, l'API retourne les mêmes données que celles affichées dans le prototype.
"""

import logging
from datetime import date, datetime

from sqlalchemy.orm import Session

from app.models.aggregates import EluStats, GroupePositionScrutin, ScrutinSaillance
from app.models.editorial import Argument, Theme, VoteCard, VoteTheme
from app.models.legislatif import Position, Resultat, Scrutin, VoteNominatif
from app.models.referentiel import (
    Chambre,
    Circonscription,
    Elu,
    GroupePolitique,
    Legislature,
    Mandat,
    TypeCirconscription,
    TypeElu,
)
from app.services.saillance import compute_saillance_score

logger = logging.getLogger(__name__)

# --- Données mock du frontend (data.js) ---

GROUPS_DATA = [
    {"code": "UP", "libelle": "Union Progressiste", "couleur_hex": "#1F8E8C", "seats": 165},
    {"code": "RD", "libelle": "Rassemblement Démocrate", "couleur_hex": "#6E7C90", "seats": 85},
    {"code": "AE", "libelle": "Alliance Écologiste", "couleur_hex": "#5C9E54", "seats": 62},
    {"code": "DS", "libelle": "Droite Sociale", "couleur_hex": "#C98A39", "seats": 135},
    {"code": "GU", "libelle": "Gauche Unie", "couleur_hex": "#9A6691", "seats": 90},
    {"code": "MS", "libelle": "Mouvement Souverainiste", "couleur_hex": "#BE5C49", "seats": 40},
]

VOTES_DATA = [
    {
        "numero": 1,
        "theme": "Logement",
        "title": "Plafonner les loyers dans les zones tendues",
        "outcome": "adopte",
        "mp_position": "pour",
        "change": "Dans les villes où les loyers s\u2019envolent, un prix maximum au m² serait fixé. Concrètement : un studio de 25 m² ne pourrait plus dépasser un plafond révisé chaque année.",
        "pour": [
            "Freine la hausse des loyers là où l\u2019offre manque le plus.",
            "Protège les locataires modestes et les jeunes actifs.",
        ],
        "contre": [
            "Risque de décourager la construction de logements neufs.",
            "Difficile à contrôler sans alourdir l\u2019administration.",
        ],
        "source": "Reformulé à partir du texte déposé en séance.",
        "pourPct": {"UP": 88, "RD": 30, "AE": 95, "DS": 15, "GU": 92, "MS": 60},
    },
    {
        "numero": 2,
        "theme": "Climat",
        "title": "Avancer la neutralité carbone de 2050 à 2040",
        "outcome": "rejete",
        "mp_position": "contre",
        "change": "La France se fixerait l\u2019objectif d\u2019équilibrer ses émissions dix ans plus tôt. Cela accélérerait la rénovation des bâtiments et la fin des moteurs thermiques.",
        "pour": [
            "Réduit plus vite l\u2019exposition au dérèglement climatique.",
            "Donne un cap clair aux entreprises et aux territoires.",
        ],
        "contre": [
            "Calendrier jugé difficile à tenir pour l\u2019industrie.",
            "Coût de transition élevé sans financement garanti.",
        ],
        "source": "Reformulé à partir de l\u2019amendement examiné.",
        "pourPct": {"UP": 35, "RD": 20, "AE": 98, "DS": 8, "GU": 80, "MS": 10},
    },
    {
        "numero": 3,
        "theme": "Pouvoir d'achat",
        "title": "Instaurer un repas à 1 \u20ac dans toutes les cantines scolaires",
        "outcome": "adopte",
        "mp_position": "pour",
        "change": "Chaque élève pourrait déjeuner à la cantine pour 1 \u20ac, l\u2019État compensant la différence auprès des communes.",
        "pour": [
            "Allège le budget des familles et lutte contre le saut de repas.",
            "Soutient une alimentation équilibrée pour tous les enfants.",
        ],
        "contre": [
            "Coût récurrent important pour les finances publiques.",
            "Communes inégales face à la mise en \u0153uvre.",
        ],
        "source": "Reformulé à partir de la proposition de loi.",
        "pourPct": {"UP": 90, "RD": 55, "AE": 88, "DS": 45, "GU": 95, "MS": 70},
    },
    {
        "numero": 4,
        "theme": "Économie",
        "title": "Rétablir un impôt sur les très grandes fortunes",
        "outcome": "rejete",
        "mp_position": "contre",
        "change": "Les patrimoines les plus élevés (au-delà de plusieurs millions d\u2019euros) seraient à nouveau taxés chaque année, hors outil de travail.",
        "pour": [
            "Demande une contribution aux patrimoines les plus aisés.",
            "Pourrait financer services publics et transition.",
        ],
        "contre": [
            "Crainte de départs de capitaux et de contribuables.",
            "Rendement réel discuté au regard des effets.",
        ],
        "source": "Reformulé à partir de l\u2019amendement débattu.",
        "pourPct": {"UP": 40, "RD": 18, "AE": 85, "DS": 10, "GU": 96, "MS": 30},
    },
    {
        "numero": 5,
        "theme": "Climat",
        "title": "Interdire les vols intérieurs quand un train de moins de 3 h existe",
        "outcome": "adopte",
        "mp_position": "abstention",
        "change": "Sur les liaisons doublées par un train direct de moins de 3 h, les vols commerciaux seraient supprimés.",
        "pour": [
            "Réduit les émissions sur des trajets courts et substituables.",
            "Encourage l\u2019usage du train sur ces lignes.",
        ],
        "contre": [
            "Impact sur certaines correspondances et l\u2019emploi aérien.",
            "Effet climat limité si l\u2019offre de train ne suit pas.",
        ],
        "source": "Reformulé à partir du texte adopté.",
        "pourPct": {"UP": 55, "RD": 40, "AE": 97, "DS": 25, "GU": 78, "MS": 20},
    },
    {
        "numero": 6,
        "theme": "Justice",
        "title": "Augmenter de 15 % le budget de la justice",
        "outcome": "adopte",
        "mp_position": "pour",
        "change": "Les moyens des tribunaux augmenteraient nettement : plus de magistrats, de greffiers et des délais de jugement raccourcis.",
        "pour": [
            "Réduit les délais et désengorge les tribunaux.",
            "Renforce l\u2019accès au droit pour tous.",
        ],
        "contre": [
            "Effort budgétaire à financer dans un contexte contraint.",
            "Efficacité dépend aussi de réformes d\u2019organisation.",
        ],
        "source": "Reformulé à partir du projet de budget.",
        "pourPct": {"UP": 80, "RD": 70, "AE": 75, "DS": 72, "GU": 82, "MS": 65},
    },
]

SEATS = {"UP": 165, "RD": 85, "AE": 62, "DS": 135, "GU": 90, "MS": 40}


def run(db: Session):
    """Insère les données de démonstration correspondant au prototype frontend."""
    # Vérifier si les données demo existent déjà
    if db.query(GroupePolitique).count() > 0:
        logger.info("Données demo déjà présentes, skip")
        return

    legislature = db.query(Legislature).filter(Legislature.numero == 17).one()

    # --- Groupes politiques ---
    groups = {}
    for g in GROUPS_DATA:
        groupe = GroupePolitique(
            code=g["code"],
            libelle=g["libelle"],
            couleur_hex=g["couleur_hex"],
            chambre=Chambre.AN,
            legislature_id=legislature.id,
        )
        db.add(groupe)
        db.flush()
        groups[g["code"]] = groupe
    logger.info(f"{len(groups)} groupes créés")

    # --- Circonscription ---
    circo = Circonscription(
        type=TypeCirconscription.LEGISLATIVE,
        libelle="2\u1d49 circ. du Val-Fleuri",
        departement="99",
    )
    db.add(circo)
    db.flush()

    # --- Élus ---
    deputy = Elu(
        type=TypeElu.DEPUTE,
        nom="Marchand",
        prenom="Hélène",
        actif=True,
    )
    db.add(deputy)
    db.flush()

    mandat_deputy = Mandat(
        elu_id=deputy.id,
        circonscription_id=circo.id,
        groupe_id=groups["UP"].id,
        date_debut=date(2024, 7, 18),
    )
    db.add(mandat_deputy)

    senator1 = Elu(
        type=TypeElu.SENATEUR,
        nom="Benali",
        prenom="Karim",
        actif=True,
    )
    db.add(senator1)
    db.flush()

    mandat_s1 = Mandat(
        elu_id=senator1.id,
        circonscription_id=circo.id,
        groupe_id=groups["DS"].id,
        date_debut=date(2023, 10, 1),
    )
    db.add(mandat_s1)

    senator2 = Elu(
        type=TypeElu.SENATEUR,
        nom="Renaud",
        prenom="Sophie",
        actif=True,
    )
    db.add(senator2)
    db.flush()

    mandat_s2 = Mandat(
        elu_id=senator2.id,
        circonscription_id=circo.id,
        groupe_id=groups["GU"].id,
        date_debut=date(2023, 10, 1),
    )
    db.add(mandat_s2)
    db.flush()

    # --- EluStats (participation, loyauté) ---
    stats_deputy = EluStats(
        elu_id=deputy.id,
        legislature_id=legislature.id,
        n_scrutins_eligibles=100,
        participation=0.82,
        loyaute=0.91,
        date_calcul=datetime.now(),
    )
    db.add(stats_deputy)

    # --- Scrutins + VoteCards + Arguments + GroupePositionScrutin ---
    themes = {t.libelle: t for t in db.query(Theme).all()}

    position_map = {
        "pour": Position.POUR,
        "contre": Position.CONTRE,
        "abstention": Position.ABSTENTION,
    }

    for v_data in VOTES_DATA:
        # Calculer n_pour et n_contre à partir des pourcentages par groupe
        total_pour = 0
        total_seats = 0
        for g_code, seats in SEATS.items():
            pct = v_data["pourPct"][g_code]
            total_pour += round(seats * pct / 100)
            total_seats += seats

        n_pour = total_pour
        n_contre = total_seats - total_pour
        resultat = Resultat.ADOPTE if v_data["outcome"] == "adopte" else Resultat.REJETE

        scrutin = Scrutin(
            chambre=Chambre.AN,
            numero=v_data["numero"],
            date=date(2025, 1, 6 + v_data["numero"]),  # dates fictives espacées
            objet_brut=v_data["title"],
            type_scrutin="public",
            nominatif=True,
            resultat=resultat,
            n_pour=n_pour,
            n_contre=n_contre,
            n_abstention=0,
            n_non_votant=0,
        )
        db.add(scrutin)
        db.flush()

        # Vote nominatif de la députée
        vn = VoteNominatif(
            scrutin_id=scrutin.id,
            elu_id=deputy.id,
            position=position_map[v_data["mp_position"]],
        )
        db.add(vn)

        # VoteCard
        vc = VoteCard(
            scrutin_id=scrutin.id,
            titre_reformule=v_data["title"],
            resume_clair=v_data["change"],
            ce_que_ca_change=v_data["change"],
            statut="publie",
            version=1,
            date_publication=datetime.now(),
            methodo_version="1.0.0",
        )
        db.add(vc)
        db.flush()

        # Arguments
        for i, texte in enumerate(v_data["pour"]):
            db.add(Argument(
                vote_card_id=vc.id, sens="pour", texte=texte, ordre=i + 1,
                source_url=v_data["source"],
            ))
        for i, texte in enumerate(v_data["contre"]):
            db.add(Argument(
                vote_card_id=vc.id, sens="contre", texte=texte, ordre=i + 1,
                source_url=v_data["source"],
            ))

        # VoteTheme
        theme = themes.get(v_data["theme"])
        if theme:
            db.add(VoteTheme(vote_card_id=vc.id, theme_id=theme.id, poids=1.0))

        # GroupePositionScrutin (depuis les pourPct du frontend)
        for g_code, pct in v_data["pourPct"].items():
            groupe = groups[g_code]
            seats = SEATS[g_code]
            g_pour = round(seats * pct / 100)
            g_contre = seats - g_pour
            g_present = seats

            pos_signee = (g_pour - g_contre) / g_present if g_present > 0 else 0
            cohesion = abs(pos_signee)

            gps = GroupePositionScrutin(
                scrutin_id=scrutin.id,
                groupe_id=groupe.id,
                n_pour=g_pour,
                n_contre=g_contre,
                n_abstention=0,
                n_present=g_present,
                position_signee=round(pos_signee, 4),
                cohesion=round(cohesion, 4),
            )
            db.add(gps)

        # ScrutinSaillance
        score, composantes = compute_saillance_score(
            n_pour=n_pour,
            n_contre=n_contre,
            scrutin_date=scrutin.date,
            reference_date=date(2025, 1, 15),
        )
        ss = ScrutinSaillance(
            scrutin_id=scrutin.id,
            score=score,
            composantes=composantes,
            methodo_version="1.0.0",
        )
        db.add(ss)

    db.flush()
    logger.info(f"{len(VOTES_DATA)} scrutins + vote_cards + agrégats créés")
    logger.info("Seed demo terminé")
