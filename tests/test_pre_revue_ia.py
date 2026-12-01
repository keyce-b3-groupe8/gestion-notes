from outils.pre_revue_ia import MARQUEUR, construire_commentaire, tronquer


def test_diff_court_inchange():
    assert tronquer("abc", taille_max=10) == "abc"


def test_diff_long_tronque():
    resultat = tronquer("x" * 30, taille_max=10)
    assert resultat.startswith("x" * 10)
    assert "20 caractères omis" in resultat


def test_commentaire_contient_le_marqueur():
    texte = construire_commentaire("Tout va bien.", "openai/gpt-4o-mini")
    assert texte.startswith(MARQUEUR)
    assert "Tout va bien." in texte
    assert "openai/gpt-4o-mini" in texte
