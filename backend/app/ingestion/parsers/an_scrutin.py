"""Parser pour les scrutins de l'Assemblée nationale.

Format source : JSON depuis data.assemblee-nationale.fr
Structure attendue : chaque scrutin contient les métadonnées + votes nominatifs
groupés par organe (groupe politique).
"""

import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ParsedVote:
    acteur_ref: str
    position: str  # "pour" | "contre" | "abstention" | "non_votant"
    par_delegation: bool = False
    groupe_ref: str | None = None


@dataclass
class ParsedScrutin:
    numero: int
    date: str
    objet: str
    type_vote: str
    resultat: str  # "adopte" | "rejete"
    n_pour: int
    n_contre: int
    n_abstention: int
    n_non_votant: int
    source_url: str | None = None
    dossier_url: str | None = None
    votes: list[ParsedVote] = field(default_factory=list)


def parse_an_scrutin(data: dict) -> ParsedScrutin | None:
    """Parse un scrutin AN au format JSON de l'open data.

    Gère les variations de structure connues entre les législatures.
    """
    try:
        scrutin = data.get("scrutin", data)

        numero = int(scrutin.get("numero", 0))
        date_scrutin = scrutin.get("dateScrutin", "")
        titre = scrutin.get("titre", scrutin.get("objet", ""))

        # Type de vote
        type_vote_obj = scrutin.get("typeVote", {})
        type_code = type_vote_obj.get("codeTypeVote", "SPS")

        # Synthèse
        synthese = scrutin.get("syntheseVote", {})
        decompte = synthese.get("decompte", {})
        n_pour = int(decompte.get("pour", synthese.get("nlesForPour", 0)))
        n_contre = int(decompte.get("contre", synthese.get("nlesForContre", 0)))
        n_abstention = int(decompte.get("abstentions", 0))
        n_non_votant = int(decompte.get("nonVotants", 0))

        # Résultat
        sort = scrutin.get("sort", {})
        code_sort = sort.get("code", "").lower() if isinstance(sort, dict) else str(sort).lower()
        resultat = "adopte" if "adopt" in code_sort else "rejete"

        parsed = ParsedScrutin(
            numero=numero,
            date=date_scrutin,
            objet=titre,
            type_vote=type_code,
            resultat=resultat,
            n_pour=n_pour,
            n_contre=n_contre,
            n_abstention=n_abstention,
            n_non_votant=n_non_votant,
        )

        # Votes nominatifs
        ventilation = scrutin.get("ventilationVotes", {})
        organe = ventilation.get("organe", {})
        groupes = organe.get("groupes", {})
        groupe_list = groupes.get("groupe", [])
        if isinstance(groupe_list, dict):
            groupe_list = [groupe_list]

        for groupe in groupe_list:
            groupe_ref = groupe.get("organeRef", "")
            vote_data = groupe.get("vote", {})
            decompte_nom = vote_data.get("decompteNominatif", {})

            for position_key, position_val in [
                ("pours", "pour"),
                ("contres", "contre"),
                ("abstentions", "abstention"),
                ("nonVotants", "non_votant"),
            ]:
                votants_container = decompte_nom.get(position_key, {})
                votant_list = votants_container.get("votant", [])
                if isinstance(votant_list, dict):
                    votant_list = [votant_list]

                for votant in votant_list:
                    acteur_ref = votant.get("acteurRef", "")
                    par_delegation = votant.get("parDelegation", "false").lower() == "true"

                    if acteur_ref:
                        parsed.votes.append(
                            ParsedVote(
                                acteur_ref=acteur_ref,
                                position=position_val,
                                par_delegation=par_delegation,
                                groupe_ref=groupe_ref,
                            )
                        )

        return parsed

    except Exception as e:
        logger.warning(f"Erreur de parsing scrutin AN : {e}")
        return None


def parse_an_scrutins_list(data: dict) -> list[ParsedScrutin]:
    """Parse une liste de scrutins AN (format export complet)."""
    scrutins_container = data.get("scrutins", {})
    scrutin_list = scrutins_container.get("scrutin", [])
    if isinstance(scrutin_list, dict):
        scrutin_list = [scrutin_list]

    results = []
    for item in scrutin_list:
        parsed = parse_an_scrutin({"scrutin": item})
        if parsed:
            results.append(parsed)

    return results
