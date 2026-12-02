from gestion_notes.__main__ import main


def test_admis_ou_ajourne(tmp_path, capsys):
    fichier = tmp_path / "notes.csv"
    fichier.write_text("Abena;12;14\nDaouda;9;8\n", encoding="utf-8")
    main([str(fichier)])
    lignes = capsys.readouterr().out.splitlines()
    assert lignes[0].startswith("  1  Abena") and lignes[0].endswith("Admis")
    assert lignes[1].startswith("  2  Daouda") and lignes[1].endswith("Ajourné")
