from gestion_notes.__main__ import main


def test_etudiant_sans_note(tmp_path, capsys):
    fichier = tmp_path / "notes.csv"
    fichier.write_text("Abena;12;14\nGaston;\n", encoding="utf-8")
    main([str(fichier)])
    sortie = capsys.readouterr()
    assert "Gaston n'a aucune note" in sortie.err
    assert "Abena" in sortie.out
    assert "Gaston" not in sortie.out
