import pytest

from outils.pre_revue_ia import MARQUEUR, construire_commentaire, lire_json, tronquer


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


def test_lire_json_valide():
    assert lire_json('{"a": 1}', "test") == {"a": 1}


def test_lire_json_invalide_montre_la_reponse():
    with pytest.raises(RuntimeError) as erreur:
        lire_json("<html>Page de connexion</html>", "GitHub Models")
    assert "GitHub Models" in str(erreur.value)
    assert "<html>Page de connexion" in str(erreur.value)
