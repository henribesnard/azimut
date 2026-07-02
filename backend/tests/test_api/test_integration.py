"""Tests d'intégration bout en bout — vérifie que l'API retourne les données
attendues par le frontend (data.js).

Chaque test correspond à un écran du prototype et valide le contrat d'interface
entre le backend et le frontend React.
"""

import pytest

# --- Données de référence du frontend (data.js) ---

FRONTEND_GROUPS = {
    "UP": {"name": "Union Progressiste", "color": "#1F8E8C"},
    "RD": {"name": "Rassemblement Démocrate", "color": "#6E7C90"},
    "AE": {"name": "Alliance Écologiste", "color": "#5C9E54"},
    "DS": {"name": "Droite Sociale", "color": "#C98A39"},
    "GU": {"name": "Gauche Unie", "color": "#9A6691"},
    "MS": {"name": "Mouvement Souverainiste", "color": "#BE5C49"},
}

FRONTEND_DEPUTY = {
    "nom": "Marchand",
    "prenom": "Hélène",
    "group": "UP",
    "circ": "2ᵉ circ. du Val-Fleuri",
    "participation": 82,
    "loyaute": 91,
}

FRONTEND_VOTES = [
    {"title": "Plafonner les loyers dans les zones tendues", "outcome": "adopte", "mp": "pour", "theme": "Logement",
     "pourPct": {"UP": 88, "RD": 30, "AE": 95, "DS": 15, "GU": 92, "MS": 60},
     "pour": ["Freine la hausse des loyers là où l\u2019offre manque le plus.",
              "Protège les locataires modestes et les jeunes actifs."],
     "contre": ["Risque de décourager la construction de logements neufs.",
                "Difficile à contrôler sans alourdir l\u2019administration."]},
    {"title": "Avancer la neutralité carbone de 2050 à 2040", "outcome": "rejete", "mp": "contre", "theme": "Climat",
     "pourPct": {"UP": 35, "RD": 20, "AE": 98, "DS": 8, "GU": 80, "MS": 10}},
    {"title": "Instaurer un repas à 1 € dans toutes les cantines scolaires", "outcome": "adopte", "mp": "pour",
     "theme": "Pouvoir d'achat",
     "pourPct": {"UP": 90, "RD": 55, "AE": 88, "DS": 45, "GU": 95, "MS": 70}},
    {"title": "Rétablir un impôt sur les très grandes fortunes", "outcome": "rejete", "mp": "contre",
     "theme": "Économie",
     "pourPct": {"UP": 40, "RD": 18, "AE": 85, "DS": 10, "GU": 96, "MS": 30}},
    {"title": "Interdire les vols intérieurs quand un train de moins de 3 h existe", "outcome": "adopte",
     "mp": "abstention", "theme": "Climat",
     "pourPct": {"UP": 55, "RD": 40, "AE": 97, "DS": 25, "GU": 78, "MS": 20}},
    {"title": "Augmenter de 15 % le budget de la justice", "outcome": "adopte", "mp": "pour", "theme": "Justice",
     "pourPct": {"UP": 80, "RD": 70, "AE": 75, "DS": 72, "GU": 82, "MS": 65}},
]

FRONTEND_ISSUES = [
    "L\u2019État devrait pouvoir plafonner les loyers dans les villes où se loger devient trop cher.",
    "Mieux vaut accélérer la sortie des énergies fossiles, même si cela coûte cher à court terme.",
    "Les très grands patrimoines devraient être davantage taxés que les revenus du travail.",
    "Pour plus de sécurité, on peut accepter davantage de caméras et de contrôles dans l\u2019espace public.",
    "La France gagnerait à décider davantage de choses en commun avec ses voisins européens.",
    "Les mêmes droits familiaux doivent s\u2019appliquer à tous les couples, sans distinction.",
    "Certains services de base (cantine, transports) devraient être gratuits, financés par l\u2019impôt.",
    "On devrait faciliter l\u2019installation d\u2019éoliennes et de panneaux, même près des villages.",
]

FRONTEND_AXES = ["Économie", "Social", "Écologie", "Sécurité", "Europe", "Société"]


# ============================================================================
# 1. GET /elus/{id} — Écran Elu.jsx
# ============================================================================

class TestEluEndpoint:
    """Valide que GET /elus/{id} retourne les données Hélène Marchand
    telles que le frontend les attend (Elu.jsx)."""

    def _get_deputy_id(self, seeded_db):
        from app.models.referentiel import Elu
        elu = seeded_db.query(Elu).filter(Elu.nom == "Marchand").one()
        return str(elu.id)

    def test_deputy_identity(self, seeded_client, seeded_db):
        """Nom, prénom, type correspondent à DEPUTY dans data.js."""
        elu_id = self._get_deputy_id(seeded_db)
        r = seeded_client.get(f"/elus/{elu_id}")
        assert r.status_code == 200
        data = r.json()

        assert data["nom"] == FRONTEND_DEPUTY["nom"]
        assert data["prenom"] == FRONTEND_DEPUTY["prenom"]
        assert data["type"] == "depute"
        assert data["actif"] is True

    def test_deputy_group(self, seeded_client, seeded_db):
        """Groupe politique = UP (Union Progressiste)."""
        elu_id = self._get_deputy_id(seeded_db)
        data = seeded_client.get(f"/elus/{elu_id}").json()

        mandat = data["mandat_actuel"]
        assert mandat is not None
        assert mandat["groupe"]["code"] == FRONTEND_DEPUTY["group"]
        assert mandat["groupe"]["couleur_hex"] == FRONTEND_GROUPS["UP"]["color"]

    def test_deputy_circonscription(self, seeded_client, seeded_db):
        """Circonscription = '2ᵉ circ. du Val-Fleuri'."""
        elu_id = self._get_deputy_id(seeded_db)
        data = seeded_client.get(f"/elus/{elu_id}").json()

        circo = data["mandat_actuel"]["circonscription"]
        assert circo["libelle"] == FRONTEND_DEPUTY["circ"]

    def test_deputy_participation(self, seeded_client, seeded_db):
        """Participation = 82 % (data.js: DEPUTY.participation = 82)."""
        elu_id = self._get_deputy_id(seeded_db)
        data = seeded_client.get(f"/elus/{elu_id}").json()

        stats = data["stats"]
        assert stats is not None
        pct = round(stats["participation"] * 100)
        assert pct == FRONTEND_DEPUTY["participation"]

    def test_deputy_loyaute(self, seeded_client, seeded_db):
        """Loyauté = 91 % (data.js: DEPUTY.loyaute = 91)."""
        elu_id = self._get_deputy_id(seeded_db)
        data = seeded_client.get(f"/elus/{elu_id}").json()

        stats = data["stats"]
        pct = round(stats["loyaute"] * 100)
        assert pct == FRONTEND_DEPUTY["loyaute"]

    def test_elu_not_found(self, seeded_client):
        """404 pour un ID inexistant."""
        r = seeded_client.get("/elus/00000000-0000-0000-0000-000000000000")
        assert r.status_code == 404


# ============================================================================
# 2. GET /votes — Écran Home.jsx (fil de vote_cards)
# ============================================================================

class TestVotesListEndpoint:
    """Valide que GET /votes retourne les 6 vote_cards publiées,
    avec les champs attendus par Home.jsx."""

    def test_returns_6_votes(self, seeded_client):
        """Le frontend attend 6 votes (VOTES.length === 6)."""
        r = seeded_client.get("/votes")
        assert r.status_code == 200
        data = r.json()
        assert len(data) == 6

    def test_vote_card_fields(self, seeded_client):
        """Chaque vote_card contient les champs nécessaires au frontend."""
        data = seeded_client.get("/votes").json()
        for card in data:
            assert "id" in card
            assert "titre_reformule" in card
            assert "date" in card
            assert "resultat" in card
            assert "themes" in card
            assert "methodo_version" in card

    def test_titles_match_frontend(self, seeded_client):
        """Les titres retournés correspondent aux titres de data.js."""
        data = seeded_client.get("/votes").json()
        api_titles = {card["titre_reformule"] for card in data}
        frontend_titles = {v["title"] for v in FRONTEND_VOTES}
        assert api_titles == frontend_titles

    def test_filter_by_theme(self, seeded_client):
        """Filtrage par thème : 2 votes 'Climat'."""
        r = seeded_client.get("/votes?theme=Climat")
        assert r.status_code == 200
        data = r.json()
        assert len(data) == 2
        for card in data:
            themes = [t["libelle"] for t in card["themes"]]
            assert "Climat" in themes


# ============================================================================
# 3. GET /votes/{id} — Écran Vote.jsx (détail complet)
# ============================================================================

class TestVoteDetailEndpoint:
    """Valide que GET /votes/{id} retourne le détail complet d'un vote
    tel qu'attendu par Vote.jsx : titre, ce_que_ca_change, arguments, groupes."""

    def _get_first_vote_id(self, seeded_client):
        cards = seeded_client.get("/votes").json()
        # Trouver le vote "Plafonner les loyers"
        for c in cards:
            if "Plafonner" in c["titre_reformule"]:
                return c["id"]
        return cards[0]["id"]

    def test_detail_fields(self, seeded_client):
        """Le détail contient scrutin, arguments, groupes, thèmes."""
        vote_id = self._get_first_vote_id(seeded_client)
        r = seeded_client.get(f"/votes/{vote_id}")
        assert r.status_code == 200
        data = r.json()

        assert "scrutin" in data
        assert "titre_reformule" in data
        assert "resume_clair" in data
        assert "ce_que_ca_change" in data
        assert "arguments_pour" in data
        assert "arguments_contre" in data
        assert "groupes" in data
        assert "themes" in data
        assert "methodo_version" in data

    def test_title_matches(self, seeded_client):
        """Le titre reformulé correspond au frontend."""
        vote_id = self._get_first_vote_id(seeded_client)
        data = seeded_client.get(f"/votes/{vote_id}").json()
        assert data["titre_reformule"] == FRONTEND_VOTES[0]["title"]

    def test_arguments_pour(self, seeded_client):
        """2 arguments 'pour' sourcés, textes correspondant à data.js."""
        vote_id = self._get_first_vote_id(seeded_client)
        data = seeded_client.get(f"/votes/{vote_id}").json()

        args_pour = data["arguments_pour"]
        assert len(args_pour) == 2
        textes = [a["texte"] for a in args_pour]
        for expected in FRONTEND_VOTES[0]["pour"]:
            assert expected in textes

    def test_arguments_contre(self, seeded_client):
        """2 arguments 'contre' sourcés."""
        vote_id = self._get_first_vote_id(seeded_client)
        data = seeded_client.get(f"/votes/{vote_id}").json()

        args_contre = data["arguments_contre"]
        assert len(args_contre) == 2
        textes = [a["texte"] for a in args_contre]
        for expected in FRONTEND_VOTES[0]["contre"]:
            assert expected in textes

    def test_6_groupes_positions(self, seeded_client):
        """6 groupes avec position signée et pourPct correspondant au frontend."""
        vote_id = self._get_first_vote_id(seeded_client)
        data = seeded_client.get(f"/votes/{vote_id}").json()

        groupes = data["groupes"]
        assert len(groupes) == 6

        # Vérifier que les codes de groupe sont présents
        codes = {g["groupe_code"] for g in groupes}
        assert codes == set(FRONTEND_GROUPS.keys())

    def test_pour_pct_matches_frontend(self, seeded_client):
        """Les pourcentages 'pour' par groupe correspondent à data.js pourPct."""
        vote_id = self._get_first_vote_id(seeded_client)
        data = seeded_client.get(f"/votes/{vote_id}").json()

        expected_pct = FRONTEND_VOTES[0]["pourPct"]
        for g in data["groupes"]:
            code = g["groupe_code"]
            # Le pour_pct est calculé depuis n_pour/n_present qui vient des seats
            # Tolérance de 1 % par arrondi
            assert abs(g["pour_pct"] - expected_pct[code]) <= 1.5, (
                f"Groupe {code}: pour_pct={g['pour_pct']}, attendu~{expected_pct[code]}"
            )

    def test_scrutin_resultat(self, seeded_client):
        """Le résultat du scrutin (adopté/rejeté) correspond au frontend."""
        vote_id = self._get_first_vote_id(seeded_client)
        data = seeded_client.get(f"/votes/{vote_id}").json()
        assert data["scrutin"]["resultat"] == "adopte"

    def test_vote_not_found(self, seeded_client):
        """404 pour un ID inexistant."""
        r = seeded_client.get("/votes/00000000-0000-0000-0000-000000000000")
        assert r.status_code == 404


# ============================================================================
# 4. GET /votes/{id}/nominatif — Écran Vote.jsx / Ecart.jsx
# ============================================================================

class TestVoteNominatifEndpoint:
    """Valide que GET /votes/{id}/nominatif?elu_id retourne la position
    de la députée sur un scrutin (mp dans data.js)."""

    def _get_ids(self, seeded_client, seeded_db):
        from app.models.referentiel import Elu
        cards = seeded_client.get("/votes").json()
        vote_id = next(c["id"] for c in cards if "Plafonner" in c["titre_reformule"])
        elu = seeded_db.query(Elu).filter(Elu.nom == "Marchand").one()
        return vote_id, str(elu.id)

    def test_deputy_voted_pour(self, seeded_client, seeded_db):
        """Sur 'Plafonner les loyers', la députée a voté 'pour' (data.js mp='Pour')."""
        vote_id, elu_id = self._get_ids(seeded_client, seeded_db)
        r = seeded_client.get(f"/votes/{vote_id}/nominatif?elu_id={elu_id}")
        assert r.status_code == 200
        data = r.json()
        assert data["position"] == "pour"

    def test_deputy_voted_contre_on_v2(self, seeded_client, seeded_db):
        """Sur 'Neutralité carbone 2040', la députée a voté 'contre'."""
        from app.models.referentiel import Elu
        cards = seeded_client.get("/votes").json()
        vote_id = next(c["id"] for c in cards if "neutralité carbone" in c["titre_reformule"].lower())
        elu = seeded_db.query(Elu).filter(Elu.nom == "Marchand").one()
        r = seeded_client.get(f"/votes/{vote_id}/nominatif?elu_id={str(elu.id)}")
        assert r.status_code == 200
        assert r.json()["position"] == "contre"

    def test_deputy_abstention_on_v5(self, seeded_client, seeded_db):
        """Sur 'Vols intérieurs', la députée s'est abstenue."""
        from app.models.referentiel import Elu
        cards = seeded_client.get("/votes").json()
        vote_id = next(c["id"] for c in cards if "vols intérieurs" in c["titre_reformule"].lower())
        elu = seeded_db.query(Elu).filter(Elu.nom == "Marchand").one()
        r = seeded_client.get(f"/votes/{vote_id}/nominatif?elu_id={str(elu.id)}")
        assert r.status_code == 200
        assert r.json()["position"] == "abstention"

    def test_nominatif_not_found(self, seeded_client):
        """404 pour un élu qui n'a pas voté sur ce scrutin."""
        cards = seeded_client.get("/votes").json()
        vote_id = cards[0]["id"]
        r = seeded_client.get(
            f"/votes/{vote_id}/nominatif?elu_id=00000000-0000-0000-0000-000000000000"
        )
        assert r.status_code == 404


# ============================================================================
# 5. GET /enjeux — Écran Swipe.jsx (onboarding)
# ============================================================================

class TestEnjeuxEndpoint:
    """Valide que GET /enjeux retourne les 8 enjeux d'onboarding
    avec leurs coefficients axiologiques (Swipe.jsx)."""

    def test_returns_8_enjeux(self, seeded_client):
        """Le frontend attend 8 enjeux (ISSUES.length === 8)."""
        r = seeded_client.get("/enjeux?set_version=1.0")
        assert r.status_code == 200
        data = r.json()
        assert data["set_version"] == "1.0"
        assert len(data["enjeux"]) == 8

    def test_enjeux_texts_match(self, seeded_client):
        """Les textes des enjeux correspondent aux ISSUES de data.js."""
        data = seeded_client.get("/enjeux?set_version=1.0").json()
        api_texts = [e["position_texte"] for e in data["enjeux"]]
        for expected_text in FRONTEND_ISSUES:
            assert expected_text in api_texts, f"Texte manquant : {expected_text[:60]}..."

    def test_enjeux_ordered(self, seeded_client):
        """Les enjeux sont ordonnés (1 à 8)."""
        data = seeded_client.get("/enjeux?set_version=1.0").json()
        ordres = [e["ordre"] for e in data["enjeux"]]
        assert ordres == list(range(1, 9))

    def test_enjeux_have_coefficients(self, seeded_client):
        """Chaque enjeu a des coefficients axiologiques sur les 6 axes."""
        data = seeded_client.get("/enjeux?set_version=1.0").json()
        for enjeu in data["enjeux"]:
            assert "coefficients" in enjeu
            assert len(enjeu["coefficients"]) > 0
            axes_presents = {c["axe_libelle"] for c in enjeu["coefficients"]}
            # Chaque enjeu couvre au moins 1 axe (les coefficients à 0 sont exclus)
            assert len(axes_presents) >= 1

    def test_coefficients_cover_all_axes(self, seeded_client):
        """L'ensemble des coefficients couvre les 6 axes."""
        data = seeded_client.get("/enjeux?set_version=1.0").json()
        all_axes = set()
        for enjeu in data["enjeux"]:
            for c in enjeu["coefficients"]:
                all_axes.add(c["axe_libelle"])
        for axe in FRONTEND_AXES:
            assert axe in all_axes, f"Axe manquant : {axe}"

    def test_coefficients_in_range(self, seeded_client):
        """Les coefficients sont dans [-1, 1]."""
        data = seeded_client.get("/enjeux?set_version=1.0").json()
        for enjeu in data["enjeux"]:
            for c in enjeu["coefficients"]:
                assert -1 <= c["coefficient"] <= 1, (
                    f"Coefficient hors bornes : {c['coefficient']} "
                    f"pour axe {c['axe_libelle']} enjeu {enjeu['ordre']}"
                )


# ============================================================================
# 6. GET /groupes/{id}/positions — Écran Ecart.jsx / MonAzimut.jsx
# ============================================================================

class TestGroupePositionsEndpoint:
    """Valide que GET /groupes/{id}/positions retourne les positions
    signées par scrutin (alimente le calcul d'accord côté client)."""

    def _get_groupe_id(self, seeded_db, code="UP"):
        from app.models.referentiel import GroupePolitique
        g = seeded_db.query(GroupePolitique).filter(GroupePolitique.code == code).one()
        return str(g.id)

    def test_returns_positions(self, seeded_client, seeded_db):
        """Le groupe UP a des positions sur les 6 scrutins."""
        gid = self._get_groupe_id(seeded_db, "UP")
        r = seeded_client.get(f"/groupes/{gid}/positions")
        assert r.status_code == 200
        data = r.json()
        assert data["groupe_code"] == "UP"
        assert len(data["positions"]) == 6

    def test_position_signee_range(self, seeded_client, seeded_db):
        """Chaque position_signee ∈ [-1, 1], cohesion ∈ [0, 1]."""
        gid = self._get_groupe_id(seeded_db, "AE")
        data = seeded_client.get(f"/groupes/{gid}/positions").json()
        for pos in data["positions"]:
            assert -1 <= pos["position_signee"] <= 1
            assert 0 <= pos["cohesion"] <= 1
            assert pos["n_present"] > 0

    def test_ae_strongly_pour_on_v2(self, seeded_client, seeded_db):
        """AE a 98% pour sur le vote climat → position_signee proche de +1."""
        gid = self._get_groupe_id(seeded_db, "AE")
        data = seeded_client.get(f"/groupes/{gid}/positions").json()
        # AE a 98% pour sur le vote neutralité carbone (pourPct.AE = 98)
        # position_signee ≈ (61-1)/62 ≈ 0.968
        max_pos = max(p["position_signee"] for p in data["positions"])
        assert max_pos > 0.9

    def test_groupe_not_found(self, seeded_client):
        """404 pour un groupe inexistant."""
        r = seeded_client.get("/groupes/00000000-0000-0000-0000-000000000000/positions")
        assert r.status_code == 404


# ============================================================================
# 7. GET /feed — Écran Home.jsx (fil hebdo)
# ============================================================================

class TestFeedEndpoint:
    """Valide que GET /feed retourne les votes candidats triés par saillance."""

    def test_feed_returns_items(self, seeded_client):
        """Le feed retourne des items avec saillance."""
        r = seeded_client.get("/feed?since=2025-01-01")
        assert r.status_code == 200
        data = r.json()
        assert "items" in data
        assert "methodo_version" in data
        assert len(data["items"]) > 0

    def test_feed_sorted_by_saillance(self, seeded_client):
        """Les items sont triés par saillance décroissante."""
        data = seeded_client.get("/feed?since=2025-01-01").json()
        scores = [item["saillance"] for item in data["items"]]
        assert scores == sorted(scores, reverse=True)

    def test_feed_item_fields(self, seeded_client):
        """Chaque item contient les champs nécessaires au frontend."""
        data = seeded_client.get("/feed?since=2025-01-01").json()
        for item in data["items"]:
            assert "vote_card_id" in item
            assert "titre_reformule" in item
            assert "date" in item
            assert "resultat" in item
            assert "themes" in item
            assert "saillance" in item
            assert "composantes_saillance" in item

    def test_feed_composantes_structure(self, seeded_client):
        """Les composantes de saillance contiennent serré, structurant, couverture, fraîcheur."""
        data = seeded_client.get("/feed?since=2025-01-01").json()
        item = data["items"][0]
        comp = item["composantes_saillance"]
        assert "serre" in comp
        assert "structurant" in comp
        assert "couverture" in comp
        assert "fraicheur" in comp


# ============================================================================
# 8. POST /compte, POST /suivi, DELETE /suivi — Écrans Reglages / MesElus
# ============================================================================

class TestCompteEndpoints:
    """Valide les endpoints d'écriture minimale pour le compte utilisateur."""

    def test_create_compte(self, seeded_client):
        """POST /compte crée un compte pseudonyme."""
        r = seeded_client.post("/compte", json={})
        assert r.status_code == 201
        data = r.json()
        assert "id" in data
        assert "date_creation" in data

    def test_create_compte_with_circo(self, seeded_client, seeded_db):
        """POST /compte avec une circonscription."""
        from app.models.referentiel import Circonscription
        circo = seeded_db.query(Circonscription).first()
        r = seeded_client.post("/compte", json={"circonscription_id": str(circo.id)})
        assert r.status_code == 201
        assert r.json()["circonscription_id"] == str(circo.id)

    def test_suivi_lifecycle(self, seeded_client, seeded_db):
        """POST /suivi → 201, DELETE /suivi/{elu_id} → 204."""
        from app.models.referentiel import Elu

        # Créer un compte
        compte = seeded_client.post("/compte", json={}).json()
        compte_id = compte["id"]

        elu = seeded_db.query(Elu).filter(Elu.nom == "Marchand").one()
        elu_id = str(elu.id)

        # Suivre
        r = seeded_client.post(
            f"/suivi?compte_id={compte_id}",
            json={"elu_id": elu_id},
        )
        assert r.status_code == 201
        assert r.json()["elu_id"] == elu_id

        # Suivre en double → 409
        r = seeded_client.post(
            f"/suivi?compte_id={compte_id}",
            json={"elu_id": elu_id},
        )
        assert r.status_code == 409

        # Arrêter de suivre
        r = seeded_client.delete(f"/suivi/{elu_id}?compte_id={compte_id}")
        assert r.status_code == 204

        # Re-supprimer → 404
        r = seeded_client.delete(f"/suivi/{elu_id}?compte_id={compte_id}")
        assert r.status_code == 404


class TestActionEndpoint:
    """POST /action — journalisation d'une action."""

    def test_log_action(self, seeded_client):
        """POST /action journalise un type d'action."""
        compte = seeded_client.post("/compte", json={}).json()
        r = seeded_client.post(
            f"/action?compte_id={compte['id']}",
            json={"type": "interpellation"},
        )
        assert r.status_code == 201
        assert r.json()["type"] == "interpellation"


# ============================================================================
# 9. GET /methodologie — Écran Confidentialite.jsx
# ============================================================================

class TestMethodologieEndpoint:
    """Valide que GET /methodologie expose les paramètres de calcul."""

    def test_formules_documented(self, seeded_client):
        """Toutes les formules de la spec sont documentées."""
        data = seeded_client.get("/methodologie").json()
        formules = data["formules"]
        assert "position_signee" in formules
        assert "cohesion" in formules
        assert "participation" in formules
        assert "loyaute" in formules
        assert "accord_elu" in formules
        assert "accord_groupe" in formules
        assert "profil_valeurs" in formules
        assert "saillance" in formules

    def test_beta_sum_is_one(self, seeded_client):
        """La somme des β de saillance vaut 1.0 (normalisation)."""
        data = seeded_client.get("/methodologie").json()
        s = data["saillance"]
        total = s["beta_serre"] + s["beta_structurant"] + s["beta_couverture"] + s["beta_fraicheur"]
        assert abs(total - 1.0) < 0.001


# ============================================================================
# 10. Cohérence croisée front ↔ back
# ============================================================================

class TestCrossConsistency:
    """Vérifie la cohérence des données entre différents endpoints,
    comme le frontend les consommerait dans un parcours réel."""

    def test_all_votes_have_6_groupes(self, seeded_client):
        """Chaque vote détaillé a exactement 6 groupes (= GROUPS dans data.js)."""
        cards = seeded_client.get("/votes").json()
        for card in cards:
            detail = seeded_client.get(f"/votes/{card['id']}").json()
            assert len(detail["groupes"]) == 6, (
                f"Vote '{detail['titre_reformule']}' a {len(detail['groupes'])} groupes au lieu de 6"
            )

    def test_deputy_has_nominatif_on_all_votes(self, seeded_client, seeded_db):
        """La députée a un vote nominatif sur chacun des 6 scrutins."""
        from app.models.referentiel import Elu
        elu = seeded_db.query(Elu).filter(Elu.nom == "Marchand").one()
        elu_id = str(elu.id)

        cards = seeded_client.get("/votes").json()
        assert len(cards) == 6

        for card in cards:
            r = seeded_client.get(f"/votes/{card['id']}/nominatif?elu_id={elu_id}")
            assert r.status_code == 200, (
                f"Nominatif manquant pour '{card['titre_reformule']}'"
            )

    def test_deputy_positions_match_frontend_mp(self, seeded_client, seeded_db):
        """La position de la députée sur chaque vote correspond à mp dans data.js."""
        from app.models.referentiel import Elu
        elu = seeded_db.query(Elu).filter(Elu.nom == "Marchand").one()
        elu_id = str(elu.id)

        cards = seeded_client.get("/votes").json()
        # Construire un mapping titre → position attendue
        expected = {v["title"]: v["mp"] for v in FRONTEND_VOTES}

        for card in cards:
            nom = seeded_client.get(
                f"/votes/{card['id']}/nominatif?elu_id={elu_id}"
            ).json()
            titre = card["titre_reformule"]
            assert nom["position"] == expected[titre], (
                f"'{titre}': position={nom['position']}, attendu={expected[titre]}"
            )

    def test_enjeux_can_produce_radar(self, seeded_client):
        """Les enjeux + coefficients permettent de calculer un profil radar 6 axes.

        Simule le calcul côté client §7.1 :
        V_j = 50 + 50 * (sum(a_ij * r_i) / sum(|a_ij|))
        """
        data = seeded_client.get("/enjeux?set_version=1.0").json()

        # Simuler un utilisateur répondant "pour" à tout
        responses = {e["id"]: 1 for e in data["enjeux"]}

        # Calculer le profil pour chaque axe
        profile = {}
        for axe in FRONTEND_AXES:
            s_j = 0.0
            sum_abs = 0.0
            for enjeu in data["enjeux"]:
                r_i = responses[enjeu["id"]]
                for c in enjeu["coefficients"]:
                    if c["axe_libelle"] == axe:
                        s_j += c["coefficient"] * r_i
                        sum_abs += abs(c["coefficient"])

            if sum_abs > 0:
                n_j = s_j / sum_abs
                v_j = round(50 + 50 * n_j)
                profile[axe] = v_j
            else:
                profile[axe] = None

        # Vérifier que chaque axe produit un score dans [0, 100]
        for axe in FRONTEND_AXES:
            assert profile[axe] is not None, f"Axe {axe} n'a pas de score"
            assert 0 <= profile[axe] <= 100, f"Axe {axe} hors bornes: {profile[axe]}"
