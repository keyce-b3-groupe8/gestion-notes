import http.server
import json
import threading

import pytest

from outils.pre_revue_ia import (
    MARQUEUR,
    ErreurHTTP,
    construire_commentaire,
    demander_avis,
    lire_json,
    requete,
    tronquer,
)


def test_diff_court_inchange():
    assert tronquer("abc", taille_max=10) == "abc"


def test_diff_long_tronque():
    resultat = tronquer("x" * 30, taille_max=10)
    assert resultat.startswith("x" * 10)
    assert "20 caractères omis" in resultat


def test_commentaire_contient_le_marqueur():
    texte = construire_commentaire("Tout va bien.", "gemini-2.5-flash")
    assert texte.startswith(MARQUEUR)
    assert "Tout va bien." in texte
    assert "gemini-2.5-flash" in texte


def test_lire_json_valide():
    assert lire_json('{"a": 1}', "test") == {"a": 1}


def test_lire_json_invalide_montre_la_reponse():
    with pytest.raises(RuntimeError) as erreur:
        lire_json("<html>Page de connexion</html>", "API Gemini")
    assert "API Gemini" in str(erreur.value)
    assert "<html>Page de connexion" in str(erreur.value)


class FauxGemini(http.server.BaseHTTPRequestHandler):
    """Répond avec les codes de la liste `codes`, puis avec un avis au format OpenAI."""

    codes = []
    recus = []

    def log_message(self, *args):
        pass

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FauxGemini.recus.append((self.headers["Authorization"], corps))
        code = FauxGemini.codes.pop(0) if FauxGemini.codes else 200
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        if code == 200:
            reponse = {"choices": [{"message": {"content": "  Avis du modèle.  "}}]}
        else:
            reponse = {"error": {"code": code}}
        self.wfile.write(json.dumps(reponse).encode())


@pytest.fixture
def faux_gemini():
    FauxGemini.codes = []
    FauxGemini.recus = []
    srv = http.server.HTTPServer(("127.0.0.1", 0), FauxGemini)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}/chat/completions"
    srv.shutdown()


def test_avis_envoie_la_cle_le_modele_et_le_diff(faux_gemini):
    avis = demander_avis("diff --git a/x b/x", "cle-test", "gemini-2.5-flash", url=faux_gemini)
    assert avis == "Avis du modèle."
    autorisation, corps = FauxGemini.recus[0]
    assert autorisation == "Bearer cle-test"
    assert corps["model"] == "gemini-2.5-flash"
    assert "diff --git a/x b/x" in corps["messages"][1]["content"]


def test_nouvel_essai_apres_503_et_429(faux_gemini):
    FauxGemini.codes = [503, 429]
    avis = demander_avis("diff", "cle", "gemini-2.5-flash", url=faux_gemini, pause=0)
    assert avis == "Avis du modèle."
    assert len(FauxGemini.recus) == 3


def test_abandon_apres_trois_essais(faux_gemini):
    FauxGemini.codes = [503, 503, 503]
    with pytest.raises(ErreurHTTP) as erreur:
        demander_avis("diff", "cle", "gemini-2.5-flash", url=faux_gemini, pause=0)
    assert erreur.value.code == 503
    assert len(FauxGemini.recus) == 3


def test_pas_de_nouvel_essai_si_cle_refusee(faux_gemini):
    FauxGemini.codes = [401]
    with pytest.raises(ErreurHTTP) as erreur:
        demander_avis("diff", "mauvaise-cle", "gemini-2.5-flash", url=faux_gemini, pause=0)
    assert erreur.value.code == 401
    assert len(FauxGemini.recus) == 1


def test_requete_vers_github_seulement_avec_en_tete_de_version():
    # L'en-tête de version de l'API GitHub ne doit pas partir chez Google.
    import urllib.request

    envoyes = []

    def faux_urlopen(req, timeout):
        envoyes.append(req)
        raise OSError("pas de réseau dans les tests")

    original = urllib.request.urlopen
    urllib.request.urlopen = faux_urlopen
    try:
        for url in ("https://api.github.com/x", "https://generativelanguage.googleapis.com/x"):
            with pytest.raises(OSError):
                requete(url, "jeton")
    finally:
        urllib.request.urlopen = original
    assert envoyes[0].has_header("X-github-api-version")
    assert not envoyes[1].has_header("X-github-api-version")
