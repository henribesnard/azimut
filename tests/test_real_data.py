"""
Tests de validation — prouve que les données servies proviennent
bien du backend PostgreSQL et non du fallback data.js statique.

Compare les réponses API avec les valeurs connues de data.js pour
confirmer que ce sont des données différentes (UUIDs, structure, etc.).
"""

import re
import httpx
import pytest

BASE = "http://localhost:3000"
API = f"{BASE}/api"

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")

# --- Valeurs statiques de data.js (pour prouver qu'on NE les utilise PAS) ---
STATIC_VOTE_IDS = {"v1", "v2", "v3", "v4", "v5", "v6"}
STATIC_DEPUTY_NAME = "Camille Lefèvre"
STATIC_ISSUE_IDS = {"i1", "i2", "i3", "i4", "i5", "i6", "i7", "i8"}


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE, timeout=15) as c:
        yield c


class TestRealDataNotStatic:
    """Prouve que les données viennent du backend, pas de data.js."""

    def test_vote_ids_are_uuids_not_v1_v2(self, client):
        """data.js utilise 'v1', 'v2'... — l'API retourne des UUIDs."""
        votes = client.get(f"{API}/votes").json()
        for v in votes:
            assert UUID_RE.match(v["id"]), f"Vote id '{v['id']}' n'est pas un UUID"
            assert v["id"] not in STATIC_VOTE_IDS, f"Vote id '{v['id']}' correspond à data.js"

    def test_deputy_name_from_seed(self, client):
        """data.js a 'Camille Lefèvre' — le seed a 'Hélène Marchand'."""
        elus = client.get(f"{API}/elus", params={"type": "depute"}).json()
        names = [f"{e['prenom']} {e['nom']}" for e in elus]
        assert STATIC_DEPUTY_NAME not in names, "Le nom statique de data.js ne devrait pas apparaître"
        assert any("Marchand" in n for n in names), "Le député seed 'Marchand' doit être présent"

    def test_enjeux_ids_are_uuids(self, client):
        """data.js utilise 'i1', 'i2'... — l'API retourne des UUIDs."""
        data = client.get(f"{API}/enjeux", params={"set_version": "1.0"}).json()
        for e in data["enjeux"]:
            assert UUID_RE.match(e["id"]), f"Enjeu id '{e['id']}' n'est pas un UUID"
            assert e["id"] not in STATIC_ISSUE_IDS

    def test_vote_detail_has_groupes_array(self, client):
        """data.js a pourPct inline — l'API a une structure groupes[] détaillée."""
        votes = client.get(f"{API}/votes").json()
        d = client.get(f"{API}/votes/{votes[0]['id']}").json()
        # L'API retourne un tableau 'groupes' avec des objets détaillés
        assert "groupes" in d
        assert isinstance(d["groupes"], list)
        assert len(d["groupes"]) == 6
        g = d["groupes"][0]
        assert "groupe_code" in g
        assert "pour_pct" in g
        assert "n_pour" in g

    def test_elu_detail_has_stats_and_mandat(self, client):
        """data.js n'a pas de stats ni mandat — l'API en a."""
        elus = client.get(f"{API}/elus", params={"type": "depute"}).json()
        d = client.get(f"{API}/elus/{elus[0]['id']}").json()
        assert "stats" in d
        assert "participation" in d["stats"]
        assert "loyaute" in d["stats"]
        assert "mandat_actuel" in d
        m = d["mandat_actuel"]
        assert "groupe" in m
        assert "circonscription" in m

    def test_senators_exist_in_api(self, client):
        """data.js a des sénateurs statiques — l'API en retourne avec des UUIDs."""
        senateurs = client.get(f"{API}/elus", params={"type": "senateur"}).json()
        assert len(senateurs) >= 2
        for s in senateurs:
            assert UUID_RE.match(s["id"])
        noms = [s["nom"] for s in senateurs]
        assert "Benali" in noms, "Sénateur Benali du seed doit être présent"
        assert "Renaud" in noms, "Sénateur Renaud du seed doit être présent"


class TestNginxProxyRouting:
    """Vérifie que nginx route correctement /api/ vers le backend."""

    def test_api_health_through_proxy(self, client):
        r = client.get(f"{API}/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}

    def test_api_404_for_unknown_endpoint(self, client):
        r = client.get(f"{API}/cette-route-nexiste-pas")
        assert r.status_code in (404, 405)

    def test_frontend_and_api_on_same_origin(self, client):
        """Frontend HTML et API répondent sur le même port (pas de CORS)."""
        html = client.get("/")
        api = client.get(f"{API}/health")
        assert html.status_code == 200
        assert api.status_code == 200
        # Même origin = pas de header CORS nécessaire
        assert "access-control-allow-origin" not in api.headers


class TestBundleContainsApiCalls:
    """Vérifie que le JS buildé contient bien les appels fetch vers /api."""

    def test_bundle_references_api(self, client):
        """Le bundle JS doit contenir '/api' ou 'VITE_API_BASE'."""
        html = client.get("/").text
        # Extraire l'URL du bundle JS principal
        js_urls = re.findall(r'/assets/[^"]+\.js', html)
        assert len(js_urls) >= 1, "Aucun bundle JS trouvé dans le HTML"

        found_api_ref = False
        for js_url in js_urls:
            r = client.get(js_url)
            assert r.status_code == 200
            if "/api" in r.text or "VITE_API_BASE" in r.text:
                found_api_ref = True
                break

        assert found_api_ref, "Aucun bundle JS ne référence /api — les appels fetch manquent"

    def test_bundle_contains_fetch_functions(self, client):
        """Le bundle doit contenir les noms des fonctions API (fetchVotes, etc.)."""
        html = client.get("/").text
        js_urls = re.findall(r'/assets/[^"]+\.js', html)
        all_js = ""
        for js_url in js_urls:
            all_js += client.get(js_url).text

        # Vérifier la présence de patterns clés de api.js
        assert "elus" in all_js, "Le bundle ne contient pas de référence à 'elus'"
        assert "votes" in all_js, "Le bundle ne contient pas de référence à 'votes'"
        assert "enjeux" in all_js, "Le bundle ne contient pas de référence à 'enjeux'"


class TestDataConsistency:
    """Vérifie la cohérence interne des données backend."""

    def test_vote_nominatif_references_valid_elu(self, client):
        """Les positions nominatives référencent bien le député existant."""
        elus = client.get(f"{API}/elus", params={"type": "depute"}).json()
        votes = client.get(f"{API}/votes").json()
        elu_id = elus[0]["id"]

        for v in votes:
            r = client.get(f"{API}/votes/{v['id']}/nominatif", params={"elu_id": elu_id})
            assert r.status_code == 200
            data = r.json()
            assert data["elu_id"] == elu_id
            assert data["position"] in ("pour", "contre", "abstention")

    def test_groupes_in_vote_detail_match_elus_groupes(self, client):
        """Les groupes dans les détails de vote correspondent aux groupes des élus."""
        votes = client.get(f"{API}/votes").json()
        d = client.get(f"{API}/votes/{votes[0]['id']}").json()
        vote_group_codes = {g["groupe_code"] for g in d["groupes"]}

        elus = client.get(f"{API}/elus").json()
        elu_group_codes = {e["groupe"]["code"] for e in elus}

        # Les groupes des élus doivent être un sous-ensemble des groupes de votes
        assert elu_group_codes.issubset(vote_group_codes), (
            f"Groupes élus {elu_group_codes} non trouvés dans groupes votes {vote_group_codes}"
        )

    def test_seed_data_counts(self, client):
        """Vérifie que les quantités de données seed sont correctes."""
        votes = client.get(f"{API}/votes").json()
        assert len(votes) == 6, f"Attendu 6 votes, obtenu {len(votes)}"

        elus = client.get(f"{API}/elus").json()
        assert len(elus) == 3, f"Attendu 3 élus (1 député + 2 sénateurs), obtenu {len(elus)}"

        data = client.get(f"{API}/enjeux", params={"set_version": "1.0"}).json()
        assert len(data["enjeux"]) == 8, f"Attendu 8 enjeux, obtenu {len(data['enjeux'])}"
