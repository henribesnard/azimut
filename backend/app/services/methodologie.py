"""Service de méthodologie — expose tous les paramètres de calcul."""

from app.config import settings


def get_methodologie() -> dict:
    """Retourne la configuration méthodologique complète (§9 GET /methodologie)."""
    return {
        "methodo_version": settings.methodo_version,
        "cohesion_threshold_tau": settings.cohesion_threshold_tau,
        "saillance": {
            "beta_serre": settings.saillance_beta_serre,
            "beta_structurant": settings.saillance_beta_structurant,
            "beta_couverture": settings.saillance_beta_couverture,
            "beta_fraicheur": settings.saillance_beta_fraicheur,
        },
        "formules": {
            "position_signee": "(n_pour - n_contre) / (n_pour + n_contre)",
            "cohesion": "|position_signee|",
            "participation": "votes_exprimes / scrutins_eligibles",
            "loyaute": "votes_alignes / scrutins_eligibles (cohesion >= tau)",
            "saillance": "beta_serre * serre + beta_structurant * structurant + beta_couverture * couverture + beta_fraicheur * fraicheur",
            "accord_elu": "1 - |s_u - s_e| / 2",
            "accord_groupe": "1 - |s_u - position_signee_g| / 2",
            "profil_valeurs": "V_j = 50 + 50 * (sum(a_ij * r_i) / sum(|a_ij|))",
        },
    }
