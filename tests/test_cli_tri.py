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


def test_tri_par_nom_garde_rang_et_decision(tmp_path, capsys):
    # Point du conflit avec #5 : trier par nom ne change ni le rang ni la décision.
    fichier = tmp_path / "notes.csv"
    fichier.write_text(NOTES, encoding="utf-8")
    main([str(fichier), "--tri", "nom"])
    sortie = capsys.readouterr().out
    # Seules les lignes du classement (qui commencent par un rang) : pas les statistiques.
    lignes = [ligne.split() for ligne in sortie.splitlines() if ligne.strip()[:1].isdigit()]
    assert lignes == [
        ["2", "Abena", "13.00", "Assez", "bien", "Admis"],
        ["3", "Bella", "9.00", "Ajourné", "Ajourné"],
        ["1", "Carine", "17.00", "Très", "bien", "Admis"],
    ]
