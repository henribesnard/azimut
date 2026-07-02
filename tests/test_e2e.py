"""
Tests E2E — validation de l'intégration frontend ↔ backend via Docker.

Prérequis : docker compose up -d --build (les 3 services doivent être healthy)
Lancer     : python -m pytest tests/test_e2e.py -v
"""

import httpx
import pytest

BASE = "http://localhost:3000"
API = f"{BASE}/api"


# ─── Helpers ──────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE, timeout=15) as c:
        yield c


# ─── 1. Frontend serving ─────────────────────────────────────────────


class TestFrontendServing:
    def test_index_returns_html(self, client):
        r = client.get("/")
        assert r.status_code == 200
        assert "text/html" in r.headers["content-type"]
        assert "Azimut" in r.text

    def test_spa_fallback(self, client):
        """Les routes SPA inconnues retournent index.html (pas 404)."""
        r = client.get("/cette-route-nexiste-pas")
        assert r.status_code == 200
        assert "text/html" in r.headers["content-type"]
        assert "Azimut" in r.text

    def test_vite_assets(self, client):
        """Le build Vite produit des assets dans /assets/."""
        r = client.get("/")
        # L'index.html référence des fichiers dans /assets/
        assert "/assets/" in r.text


# ─── 2. Proxy API ────────────────────────────────────────────────────


class TestProxyHealth:
    def test_health(self, client):
        r = client.get(f"{API}/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


class TestProxyVotes:
    def test_votes_list(self, client):
        r = client.get(f"{API}/votes")
        assert r.status_code == 200
        votes = r.json()
        assert len(votes) == 6
        for v in votes:
            assert "id" in v
            assert "titre_reformule" in v
            assert "resultat" in v

    def test_vote_detail(self, client):
        votes = client.get(f"{API}/votes").json()
        vote_id = votes[0]["id"]
        r = client.get(f"{API}/votes/{vote_id}")
        assert r.status_code == 200
        d = r.json()
        assert "groupes" in d
        assert len(d["groupes"]) == 6
        assert "arguments_pour" in d
        assert "arguments_contre" in d
        # Chaque groupe a un pour_pct
        for g in d["groupes"]:
            assert "pour_pct" in g

    def test_vote_nominatif(self, client):
        votes = client.get(f"{API}/votes").json()
        elus = client.get(f"{API}/elus?type=depute").json()
        vote_id = votes[0]["id"]
        elu_id = elus[0]["id"]
        r = client.get(f"{API}/votes/{vote_id}/nominatif", params={"elu_id": elu_id})
        assert r.status_code == 200
        d = r.json()
        assert "position" in d
        assert d["position"] in ("pour", "contre", "abstention")


class TestProxyElus:
    def test_elus_list(self, client):
        r = client.get(f"{API}/elus")
        assert r.status_code == 200
        elus = r.json()
        assert len(elus) >= 3  # 1 député + 2 sénateurs

    def test_elus_filter_depute(self, client):
        r = client.get(f"{API}/elus", params={"type": "depute"})
        assert r.status_code == 200
        deputes = r.json()
        assert len(deputes) >= 1
        # Hélène Marchand
        assert any(e["prenom"] == "Hélène" and e["nom"] == "Marchand" for e in deputes)

    def test_elus_filter_senateur(self, client):
        r = client.get(f"{API}/elus", params={"type": "senateur"})
        assert r.status_code == 200
        senateurs = r.json()
        assert len(senateurs) >= 2

    def test_elu_detail(self, client):
        elus = client.get(f"{API}/elus?type=depute").json()
        elu_id = elus[0]["id"]
        r = client.get(f"{API}/elus/{elu_id}")
        assert r.status_code == 200
        d = r.json()
        assert d["prenom"] == "Hélène"
        assert d["nom"] == "Marchand"
        assert "stats" in d
        assert "participation" in d["stats"]
        assert "loyaute" in d["stats"]


class TestProxyEnjeux:
    def test_enjeux_list(self, client):
        r = client.get(f"{API}/enjeux", params={"set_version": "1.0"})
        assert r.status_code == 200
        data = r.json()
        enjeux = data["enjeux"]
        assert len(enjeux) == 8
        for e in enjeux:
            assert "position_texte" in e
            assert "coefficients" in e


class TestProxyFeed:
    def test_feed_returns_items(self, client):
        r = client.get(f"{API}/feed", params={"since": "2025-01-01"})
        assert r.status_code == 200
        items = r.json()
        assert len(items) > 0


class TestProxyMethodologie:
    def test_methodologie(self, client):
        r = client.get(f"{API}/methodologie")
        assert r.status_code == 200
        d = r.json()
        assert "formules" in d
        assert "saillance" in d


class TestProxyCompte:
    def test_create_compte(self, client):
        r = client.post(f"{API}/compte", json={})
        assert r.status_code == 201
        d = r.json()
        assert "id" in d


# ─── 3. Parcours utilisateur (séquence frontend) ─────────────────────


class TestUserBootstrap:
    """Simule la séquence de chargement du frontend (loadData dans context.jsx)."""

    def test_full_bootstrap_sequence(self, client):
        # Étape 1 : découvrir les élus
        elus = client.get(f"{API}/elus").json()
        depute = next(e for e in elus if e.get("groupe", {}).get("code") == "UP")
        depute_id = depute["id"]

        # Étape 2 : détail député
        detail = client.get(f"{API}/elus/{depute_id}").json()
        assert detail["prenom"] == "Hélène"

        # Étape 3 : liste des votes
        votes = client.get(f"{API}/votes").json()
        assert len(votes) == 6

        # Étape 4 : détails de chaque vote
        details = []
        for v in votes:
            d = client.get(f"{API}/votes/{v['id']}").json()
            details.append(d)
            assert len(d["groupes"]) == 6

        # Étape 5 : position nominative du député sur chaque vote
        positions = []
        for v in votes:
            r = client.get(f"{API}/votes/{v['id']}/nominatif", params={"elu_id": depute_id})
            assert r.status_code == 200
            positions.append(r.json()["position"])
        assert all(p in ("pour", "contre", "abstention") for p in positions)

        # Étape 6 : enjeux
        enjeux_data = client.get(f"{API}/enjeux", params={"set_version": "1.0"}).json()
        assert len(enjeux_data["enjeux"]) == 8

    def test_deputy_stats_match_seed(self, client):
        """Les stats du député correspondent aux données seed."""
        elus = client.get(f"{API}/elus?type=depute").json()
        depute_id = elus[0]["id"]
        detail = client.get(f"{API}/elus/{depute_id}").json()
        stats = detail["stats"]
        # Seed : participation=0.82, loyauté=0.91
        assert abs(stats["participation"] - 0.82) < 0.01
        assert abs(stats["loyaute"] - 0.91) < 0.01

    def test_create_compte_via_proxy(self, client):
        """Vérifie qu'un compte peut être créé via le proxy nginx."""
        r = client.post(f"{API}/compte", json={"consentements": {"analytics": True}})
        assert r.status_code == 201
        compte = r.json()
        assert "id" in compte
        assert "date_creation" in compte
