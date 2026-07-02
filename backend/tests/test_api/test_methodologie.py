"""Test de l'endpoint /methodologie."""


def test_methodologie(client):
    response = client.get("/methodologie")
    assert response.status_code == 200
    data = response.json()

    assert "methodo_version" in data
    assert data["methodo_version"] == "1.0.0"

    assert "cohesion_threshold_tau" in data
    assert data["cohesion_threshold_tau"] == 0.5

    assert "saillance" in data
    saillance = data["saillance"]
    assert saillance["beta_serre"] == 0.3
    assert saillance["beta_structurant"] == 0.25
    assert saillance["beta_couverture"] == 0.2
    assert saillance["beta_fraicheur"] == 0.25

    assert "formules" in data
    formules = data["formules"]
    assert "position_signee" in formules
    assert "participation" in formules
    assert "loyaute" in formules
    assert "accord_elu" in formules
    assert "profil_valeurs" in formules
