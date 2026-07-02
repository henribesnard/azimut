"""Tests des formules d'agrégation — §7.3, §7.4, §7.5 de la spécification."""

from app.models.legislatif import Position
from app.services.aggregation import (
    compute_cohesion,
    compute_loyaute,
    compute_participation,
    compute_position_signee,
    is_aligned,
)


class TestPositionSignee:
    """§7.3 : position_signee = (n_pour - n_contre) / (n_pour + n_contre)"""

    def test_unanime_pour(self):
        assert compute_position_signee(100, 0) == 1.0

    def test_unanime_contre(self):
        assert compute_position_signee(0, 100) == -1.0

    def test_egalite(self):
        assert compute_position_signee(50, 50) == 0.0

    def test_majorite_pour(self):
        # 80 pour, 20 contre → (80-20)/(80+20) = 0.6
        assert compute_position_signee(80, 20) == 0.6

    def test_majorite_contre(self):
        # 30 pour, 70 contre → (30-70)/(30+70) = -0.4
        assert compute_position_signee(30, 70) == -0.4

    def test_zero_votants(self):
        assert compute_position_signee(0, 0) == 0.0

    def test_resultats_serres(self):
        # 51 pour, 49 contre → 0.02
        result = compute_position_signee(51, 49)
        assert abs(result - 0.02) < 0.001


class TestCohesion:
    """§7.3 : cohesion = |position_signee|"""

    def test_unanime(self):
        assert compute_cohesion(1.0) == 1.0
        assert compute_cohesion(-1.0) == 1.0

    def test_divise(self):
        assert compute_cohesion(0.0) == 0.0

    def test_partiel(self):
        assert compute_cohesion(0.6) == 0.6
        assert compute_cohesion(-0.4) == 0.4


class TestParticipation:
    """§7.4 : participation = votes_exprimés / scrutins_éligibles"""

    def test_participation_complete(self):
        assert compute_participation(100, 100) == 1.0

    def test_participation_partielle(self):
        assert compute_participation(82, 100) == 0.82

    def test_participation_zero(self):
        assert compute_participation(0, 100) == 0.0

    def test_zero_eligible(self):
        assert compute_participation(0, 0) == 0.0

    def test_maquette_helene(self):
        """Maquette : Hélène Marchand = 82 %"""
        assert compute_participation(82, 100) == 0.82


class TestLoyaute:
    """§7.5 : loyauté = votes_alignés / scrutins_éligibles"""

    def test_parfaitement_loyal(self):
        assert compute_loyaute(100, 100) == 1.0

    def test_loyaute_partielle(self):
        assert compute_loyaute(91, 100) == 0.91

    def test_dissident(self):
        assert compute_loyaute(0, 100) == 0.0

    def test_zero_eligible(self):
        assert compute_loyaute(0, 0) == 0.0

    def test_maquette_helene(self):
        """Maquette : Hélène Marchand = 91 %"""
        assert compute_loyaute(91, 100) == 0.91


class TestIsAligned:
    """Vérifie l'alignement élu ↔ groupe."""

    def test_pour_positif(self):
        assert is_aligned(Position.POUR, 0.6) is True

    def test_contre_negatif(self):
        assert is_aligned(Position.CONTRE, -0.6) is True

    def test_pour_negatif(self):
        assert is_aligned(Position.POUR, -0.6) is False

    def test_contre_positif(self):
        assert is_aligned(Position.CONTRE, 0.6) is False

    def test_abstention_zero(self):
        assert is_aligned(Position.ABSTENTION, 0.0) is True


class TestAccordTable:
    """§7.2 : table d'accord utilisateur × élu.

    a(v) = 1 - |s_u - s_e| / 2

    | Utilisateur \\ Élu | Pour(+1) | Contre(-1) | Abstention(0) |
    |---|---|---|---|
    | Pour (+1)          | 1.0      | 0.0        | 0.5           |
    | Pas d'accord (-1)  | 0.0      | 1.0        | 0.5           |
    | Nuancé (0)         | 0.5      | 0.5        | 1.0           |
    """

    @staticmethod
    def accord(s_u: float, s_e: float) -> float:
        return 1 - abs(s_u - s_e) / 2

    def test_meme_position_pour(self):
        assert self.accord(1, 1) == 1.0

    def test_meme_position_contre(self):
        assert self.accord(-1, -1) == 1.0

    def test_oppose(self):
        assert self.accord(1, -1) == 0.0
        assert self.accord(-1, 1) == 0.0

    def test_nuance_vs_pour(self):
        assert self.accord(0, 1) == 0.5

    def test_nuance_vs_contre(self):
        assert self.accord(0, -1) == 0.5

    def test_pour_vs_abstention(self):
        assert self.accord(1, 0) == 0.5

    def test_nuance_vs_abstention(self):
        assert self.accord(0, 0) == 1.0
