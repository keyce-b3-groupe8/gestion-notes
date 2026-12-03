from gestion_notes.stats import ecart, mediane, statistiques, taux_reussite


def test_ecart():
    assert ecart([8, 12, 17]) == 9


def test_mediane():
    assert mediane([12, 8, 17]) == 12
    assert mediane([8, 10, 12, 14]) == 11


def test_taux_reussite():
    assert taux_reussite([8, 12, 15, 9]) == 0.5


def test_statistiques():
    s = statistiques([8, 12, 16])
    assert s == {"moyenne": 12, "mediane": 12, "ecart": 8, "reussite": 2 / 3}
