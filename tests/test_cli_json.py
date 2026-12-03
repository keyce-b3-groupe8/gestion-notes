import json

from gestion_notes.__main__ import main


def test_option_json(tmp_path):
    notes = tmp_path / "notes.csv"
    notes.write_text("Abena;12;14\nCarine;16;18\n", encoding="utf-8")
    sortie = tmp_path / "classement.json"
    main([str(notes), "--json", str(sortie)])
    donnees = json.loads(sortie.read_text(encoding="utf-8"))
    assert [d["nom"] for d in donnees] == ["Carine", "Abena"]
