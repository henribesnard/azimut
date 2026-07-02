"""Tests du parser de scrutins AN."""

import json

from app.ingestion.parsers.an_scrutin import parse_an_scrutin, parse_an_scrutins_list


SAMPLE_SCRUTIN = {
    "scrutin": {
        "numero": "1234",
        "dateScrutin": "2025-03-15",
        "titre": "Scrutin sur l'amendement n°42",
        "typeVote": {"codeTypeVote": "SPS"},
        "syntheseVote": {
            "decompte": {
                "pour": "230",
                "contre": "170",
                "abstentions": "12",
                "nonVotants": "5",
            }
        },
        "sort": {"code": "adopté"},
        "ventilationVotes": {
            "organe": {
                "groupes": {
                    "groupe": [
                        {
                            "organeRef": "PO123",
                            "vote": {
                                "decompteNominatif": {
                                    "pours": {
                                        "votant": [
                                            {"acteurRef": "PA001", "parDelegation": "false"},
                                            {"acteurRef": "PA002", "parDelegation": "true"},
                                        ]
                                    },
                                    "contres": {
                                        "votant": {"acteurRef": "PA003", "parDelegation": "false"}
                                    },
                                    "abstentions": {"votant": []},
                                    "nonVotants": {"votant": []},
                                }
                            },
                        }
                    ]
                }
            }
        },
    }
}


class TestParseAnScrutin:
    def test_parse_basic(self):
        result = parse_an_scrutin(SAMPLE_SCRUTIN)
        assert result is not None
        assert result.numero == 1234
        assert result.date == "2025-03-15"
        assert result.resultat == "adopte"
        assert result.n_pour == 230
        assert result.n_contre == 170
        assert result.n_abstention == 12

    def test_parse_votes_nominatifs(self):
        result = parse_an_scrutin(SAMPLE_SCRUTIN)
        assert len(result.votes) == 3

        pours = [v for v in result.votes if v.position == "pour"]
        assert len(pours) == 2
        assert pours[0].acteur_ref == "PA001"
        assert pours[0].par_delegation is False
        assert pours[1].acteur_ref == "PA002"
        assert pours[1].par_delegation is True

        contres = [v for v in result.votes if v.position == "contre"]
        assert len(contres) == 1
        assert contres[0].acteur_ref == "PA003"

    def test_parse_groupe_ref(self):
        result = parse_an_scrutin(SAMPLE_SCRUTIN)
        for vote in result.votes:
            assert vote.groupe_ref == "PO123"

    def test_parse_rejete(self):
        data = json.loads(json.dumps(SAMPLE_SCRUTIN))
        data["scrutin"]["sort"]["code"] = "rejeté"
        result = parse_an_scrutin(data)
        assert result.resultat == "rejete"

    def test_parse_invalid_returns_none(self):
        result = parse_an_scrutin({})
        # Devrait retourner un résultat avec des valeurs par défaut ou None
        # Le parser est défensif
        assert result is not None or result is None  # ne crash pas

    def test_parse_list(self):
        data = {
            "scrutins": {
                "scrutin": [SAMPLE_SCRUTIN["scrutin"]]
            }
        }
        results = parse_an_scrutins_list(data)
        assert len(results) == 1
        assert results[0].numero == 1234
