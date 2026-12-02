import http.server
import json
import threading

import pytest

from outils.pre_revue_ia import (
    MARQUEUR,
    construire_commentaire,
    hote_de_confiance,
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


class FauxServeur(http.server.BaseHTTPRequestHandler):
    """/depart redirige vers /cible, comme peut le faire l'API GitHub Models.

    /cible renvoie le corps reçu en POST, et « OK » en GET : c'est la réponse
    obtenue quand une redirection transforme le POST en GET.
    """

    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path == "/depart":
            self.send_response(302)
            self.send_header("Location", "/cible")
            self.end_headers()
            return
        corps = self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"recu": json.loads(corps)}).encode())

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"OK\r\n")


@pytest.fixture
def serveur():
    srv = http.server.HTTPServer(("127.0.0.1", 0), FauxServeur)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


def test_redirection_garde_le_post_et_son_corps(serveur):
    reponse = requete(f"{serveur}/depart", "jeton", "POST", {"diff": "abc"}, json_attendu=True)
    assert reponse == {"recu": {"diff": "abc"}}


def test_reponse_non_json_donne_url_et_statut(serveur):
    with pytest.raises(RuntimeError) as erreur:
        requete(f"{serveur}/cible", "jeton", json_attendu=True)
    message = str(erreur.value)
    assert "/cible" in message
    assert "HTTP 200" in message
    assert "text/plain" in message
    assert "OK" in message


def test_jeton_envoye_seulement_a_github():
    assert hote_de_confiance("https://models.github.ai/inference/chat/completions")
    assert hote_de_confiance("https://api.github.com/repos/a/b")
    assert not hote_de_confiance("https://exemple.com/vol-de-jeton")
    assert not hote_de_confiance("https://github.ai.exemple.com/")
