"""Tests du calcul de saillance — §7.7 de la spécification."""

from datetime import date

from app.services.saillance import compute_fraicheur, compute_serre


class TestSerre:
    """Score serré : 1 - |n_pour - n_contre| / (n_pour + n_contre)"""

    def test_vote_serre(self):
        """51/49 → très serré ≈ 0.98"""
        result = compute_serre(51, 49)
        assert abs(result - 0.98) < 0.01

    def test_vote_unanime(self):
        """100/0 → pas du tout serré = 0"""
        assert compute_serre(100, 0) == 0.0

    def test_vote_egalite(self):
        """50/50 → parfaitement serré = 1.0"""
        assert compute_serre(50, 50) == 1.0

    def test_vote_desequilibre(self):
        """300/100 → (300-100)/(300+100) = 0.5 → serré = 0.5"""
        assert compute_serre(300, 100) == 0.5

    def test_zero_votants(self):
        assert compute_serre(0, 0) == 0.0


class TestFraicheur:
    """Décroissance exponentielle avec demi-vie de 30 jours."""

    def test_jour_meme(self):
        """Le jour même → fraîcheur = 1.0"""
        today = date(2025, 6, 15)
        assert compute_fraicheur(today, today) == 1.0

    def test_demi_vie(self):
        """Après 30 jours → fraîcheur = 0.5"""
        scrutin_date = date(2025, 5, 16)
        ref = date(2025, 6, 15)
        result = compute_fraicheur(scrutin_date, ref)
        assert abs(result - 0.5) < 0.01

    def test_double_demi_vie(self):
        """Après 60 jours → fraîcheur = 0.25"""
        scrutin_date = date(2025, 4, 16)
        ref = date(2025, 6, 15)
        result = compute_fraicheur(scrutin_date, ref)
        assert abs(result - 0.25) < 0.01

    def test_futur(self):
        """Date dans le futur → fraîcheur = 1.0"""
        scrutin_date = date(2025, 6, 20)
        ref = date(2025, 6, 15)
        assert compute_fraicheur(scrutin_date, ref) == 1.0

    def test_tres_ancien(self):
        """180 jours → très faible"""
        scrutin_date = date(2024, 12, 18)
        ref = date(2025, 6, 15)
        result = compute_fraicheur(scrutin_date, ref)
        assert result < 0.02
