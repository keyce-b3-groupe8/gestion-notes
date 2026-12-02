import pytest

from gestion_notes.notes import admis, mention, moyenne


def test_moyenne_simple():
    assert moyenne([10, 12, 14]) == 12


def test_moyenne_ponderee():
    # 10 x 1 + 16 x 2 = 42, divisé par 3
    assert moyenne([10, 16], [1, 2]) == 14


def test_coefficients_egaux_donnent_la_moyenne_simple():
    assert moyenne([10, 12, 14], [2, 2, 2]) == moyenne([10, 12, 14])


def test_moyenne_ponderee_arrondie():
    assert moyenne([10, 13], [2, 1]) == 11


def test_coefficients_mauvaise_longueur():
    with pytest.raises(ValueError):
        moyenne([10, 12], [1])


def test_coefficients_negatifs_ou_nuls():
    with pytest.raises(ValueError):
        moyenne([10, 12], [1, -1])
    with pytest.raises(ValueError):
        moyenne([10, 12], [0, 0])


def test_mentions():
    assert mention(8) == "Ajourné"
    assert mention(11) == "Passable"
    assert mention(13) == "Assez bien"
    assert mention(15) == "Bien"
    assert mention(17.5) == "Très bien"


def test_mention_excellent():
    assert mention(18) == "Excellent"
    assert mention(20) == "Excellent"
    assert mention(17.99) == "Très bien"


def test_admis():
    assert admis(10)
    assert not admis(9.99)


def test_moyenne_liste_vide():
    with pytest.raises(ValueError, match="aucune note"):
        moyenne([])
