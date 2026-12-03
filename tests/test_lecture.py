from gestion_notes.lecture import lire_csv


def test_lecture(tmp_path):
    fichier = tmp_path / "notes.csv"
    fichier.write_text("# nom;notes\nAbena;12;14,5\nBella;10\n", encoding="utf-8")
    assert lire_csv(fichier) == {"Abena": [12.0, 14.5], "Bella": [10.0]}


def test_lecture_utf8_avec_bom(tmp_path):
    # Excel sous Windows enregistre les CSV en « UTF-8 avec BOM » (octets EF BB BF au début).
    fichier = tmp_path / "notes.csv"
    fichier.write_bytes("# nom;notes\nAbena;12;14\n".encode("utf-8-sig"))
    assert lire_csv(fichier) == {"Abena": [12.0, 14.0]}
