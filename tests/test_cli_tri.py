from gestion_notes.__main__ import main

NOTES = "Bella;9;9\nAbena;12;14\nCarine;16;18\n"


def noms_affiches(sortie):
    return [ligne.split()[1] for ligne in sortie.splitlines() if ligne.strip()[:1].isdigit()]


def test_tri_par_moyenne_par_defaut(tmp_path, capsys):
    fichier = tmp_path / "notes.csv"
    fichier.write_text(NOTES, encoding="utf-8")
    main([str(fichier)])
    assert noms_affiches(capsys.readouterr().out) == ["Carine", "Abena", "Bella"]


def test_tri_par_nom(tmp_path, capsys):
    fichier = tmp_path / "notes.csv"
    fichier.write_text(NOTES, encoding="utf-8")
    main([str(fichier), "--tri", "nom"])
    assert noms_affiches(capsys.readouterr().out) == ["Abena", "Bella", "Carine"]
