from gestion_notes.__main__ import main


def test_statistiques_affichees(tmp_path, capsys):
    fichier = tmp_path / "notes.csv"
    fichier.write_text("Abena;12;14\nDaouda;9;8\n", encoding="utf-8")
    main([str(fichier)])
    sortie = capsys.readouterr().out
    assert "Moyenne de la promotion :  10.75" in sortie
    assert "Taux de réussite        :    50%" in sortie
