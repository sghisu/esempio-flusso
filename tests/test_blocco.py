import os

import pytest

from renamer import blocco
from renamer.blocco import ErroreCollisione, calcola_piano, nome_nuovo
from renamer.cli import main


def crea(cartella, *nomi):
    for nome in nomi:
        (cartella / nome).write_text("x")


def nomi_in(cartella):
    return sorted(p.name for p in cartella.iterdir())


def fs_senza_maiuscole(cartella):
    sonda = cartella / "SoNdA"
    sonda.write_text("x")
    try:
        return (cartella / "sonda").exists()
    finally:
        sonda.unlink()


@pytest.mark.parametrize(
    "vecchio, nuovo",
    [
        ("Foto Mare.JPG", "foto-mare.jpg"),
        ("a.b.tar.gz", "a-b-tar.gz"),
        ("Città Vecchia.txt", "citta-vecchia.txt"),
        ("già-ok.txt", "gia-ok.txt"),
        ("report.txt", "report.txt"),
        ("???.txt", ""),
        ("日本.txt", ""),
    ],
)
def test_nome_nuovo(vecchio, nuovo):
    assert nome_nuovo(vecchio) == nuovo


def test_piano_e_funzione_pura():
    piano = calcola_piano(["Foto Mare.JPG", "report.txt", "???.txt"], ["x"])
    assert piano.rinomine == [("Foto Mare.JPG", "foto-mare.jpg")]
    assert piano.invariati == 1
    assert piano.saltati == ["???.txt"]


def test_piano_collisione_tra_due_file():
    with pytest.raises(ErroreCollisione) as e:
        calcola_piano(["A B.txt", "a-b.TXT"])
    assert len(e.value.conflitti) == 1


def test_piano_collisione_con_voce_esistente():
    with pytest.raises(ErroreCollisione):
        calcola_piano(["Foto Mare.txt"], ["FOTO-MARE.TXT"])


def test_esempi_rinominati(tmp_path, capsys):
    crea(tmp_path, "Foto Mare.JPG", "a.b.tar.gz", "Città Vecchia.txt", "già-ok.txt")
    assert main([str(tmp_path)]) == 0
    assert nomi_in(tmp_path) == [
        "a-b-tar.gz",
        "citta-vecchia.txt",
        "foto-mare.jpg",
        "gia-ok.txt",
    ]
    out = capsys.readouterr().out
    assert "Foto Mare.JPG -> foto-mare.jpg" in out
    assert out.strip().splitlines()[-1] == "Riepilogo: 4 rinominati, 0 invariati, 0 saltati"


def test_invariati_contati(tmp_path, capsys):
    crea(tmp_path, "report.txt", "Altro File.txt")
    assert main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "report.txt ->" not in out
    assert "1 rinominati, 1 invariati, 0 saltati" in out


def test_nascosti_sottocartelle_ignorati(tmp_path):
    crea(tmp_path, ".Nascosto File.txt")
    (tmp_path / "Sotto Cartella").mkdir()
    crea(tmp_path / "Sotto Cartella", "Dentro File.txt")
    assert main([str(tmp_path)]) == 0
    assert nomi_in(tmp_path) == [".Nascosto File.txt", "Sotto Cartella"]
    assert nomi_in(tmp_path / "Sotto Cartella") == ["Dentro File.txt"]


def test_link_simbolici_ignorati(tmp_path):
    cartella = tmp_path / "c"
    cartella.mkdir()
    crea(tmp_path, "Bersaglio Fuori.txt")
    try:
        os.symlink(tmp_path / "Bersaglio Fuori.txt", cartella / "Il Link.txt")
    except (OSError, NotImplementedError):
        pytest.skip("link simbolici non permessi")
    assert main([str(cartella)]) == 0
    assert nomi_in(cartella) == ["Il Link.txt"]
    assert nomi_in(tmp_path) == ["Bersaglio Fuori.txt", "c"]


def test_slug_vuoto_saltato_e_segnalato(tmp_path, capsys):
    crea(tmp_path, "!!!.txt", "日本.txt", "Buon Giorno.txt")
    assert main([str(tmp_path)]) == 0
    assert nomi_in(tmp_path) == ["!!!.txt", "buon-giorno.txt", "日本.txt"]
    cattura = capsys.readouterr()
    assert "!!!.txt" in cattura.err and "日本.txt" in cattura.err
    assert "1 rinominati, 0 invariati, 2 saltati" in cattura.out


def test_collisione_tra_due_file(tmp_path, capsys):
    crea(tmp_path, "Foto Mare.txt", "foto-mare.TXT", "Altro File.txt")
    assert main([str(tmp_path)]) == 1
    assert nomi_in(tmp_path) == ["Altro File.txt", "Foto Mare.txt", "foto-mare.TXT"]
    assert "Foto Mare.txt" in capsys.readouterr().err


def test_collisione_con_file_esistente(tmp_path, capsys):
    crea(tmp_path, "Foto Mare.txt", "foto-mare.txt", "Altro File.txt")
    assert main([str(tmp_path)]) == 1
    assert nomi_in(tmp_path) == ["Altro File.txt", "Foto Mare.txt", "foto-mare.txt"]
    assert "esiste già" in capsys.readouterr().err


def test_collisione_con_sottocartella(tmp_path):
    crea(tmp_path, "Foto Mare")
    (tmp_path / "foto-mare").mkdir()
    assert main([str(tmp_path)]) == 1
    assert nomi_in(tmp_path) == ["Foto Mare", "foto-mare"]


def test_collisione_solo_maiuscole(tmp_path):
    crea(tmp_path, "A B.txt", "a-b.TXT")
    assert main([str(tmp_path)]) == 1
    assert nomi_in(tmp_path) == ["A B.txt", "a-b.TXT"]


def test_cambio_solo_maiuscole(tmp_path, capsys):
    crea(tmp_path, "Foto.TXT")
    assert main([str(tmp_path)]) == 0
    assert nomi_in(tmp_path) == ["foto.txt"]
    assert "Foto.TXT -> foto.txt" in capsys.readouterr().out


def test_cambio_solo_maiuscole_dry_run(tmp_path):
    crea(tmp_path, "Foto.TXT")
    assert main([str(tmp_path), "--dry-run"]) == 0
    assert nomi_in(tmp_path) == ["Foto.TXT"]


def test_cambio_maiuscole_non_collide_su_fs_distinguente(tmp_path):
    if fs_senza_maiuscole(tmp_path):
        pytest.skip("file system senza distinzione di maiuscole")
    crea(tmp_path, "Foto.TXT", "foto.txt")
    assert main([str(tmp_path)]) == 1
    assert nomi_in(tmp_path) == ["Foto.TXT", "foto.txt"]


def test_dry_run_non_modifica(tmp_path, capsys):
    crea(tmp_path, "Foto Mare.JPG", "report.txt")
    assert main([str(tmp_path), "--dry-run"]) == 0
    assert nomi_in(tmp_path) == ["Foto Mare.JPG", "report.txt"]
    out = capsys.readouterr().out
    assert "Foto Mare.JPG -> foto-mare.jpg" in out
    assert "1 rinominati, 1 invariati, 0 saltati" in out


def test_dry_run_stessi_controlli(tmp_path):
    crea(tmp_path, "A B.txt", "a-b.TXT")
    assert main([str(tmp_path), "--dry-run"]) == 1


def test_dry_run_stesso_output(tmp_path, capsys):
    crea(tmp_path, "Foto Mare.JPG", "Città.txt")
    main([str(tmp_path), "--dry-run"])
    simulato = capsys.readouterr().out
    main([str(tmp_path)])
    assert capsys.readouterr().out == simulato


def test_cartella_inesistente(tmp_path, capsys):
    assert main([str(tmp_path / "non-esiste")]) == 2
    assert capsys.readouterr().err


def test_percorso_che_e_un_file(tmp_path):
    crea(tmp_path, "file.txt")
    assert main([str(tmp_path / "file.txt")]) == 2


def test_cartella_vuota(tmp_path, capsys):
    assert main([str(tmp_path)]) == 0
    assert "0 rinominati, 0 invariati, 0 saltati" in capsys.readouterr().out


def test_senza_argomenti_stampa_aiuto(capsys):
    assert main([]) == 0
    assert "usage" in capsys.readouterr().out


def test_errore_durante_rinomina(tmp_path, monkeypatch, capsys):
    crea(tmp_path, "Uno Due.txt", "Tre Quattro.txt", "Cinque Sei.txt")
    reale = os.rename
    chiamate = []

    def rename_con_errore(src, dst):
        chiamate.append(src)
        if len(chiamate) == 2:
            raise PermissionError("file in uso")
        reale(src, dst)

    monkeypatch.setattr(blocco.os, "rename", rename_con_errore)
    assert main([str(tmp_path)]) == 3

    # ordine alfabetico: "Cinque Sei" riuscito, "Tre Quattro" fallito, stop
    assert nomi_in(tmp_path) == ["Tre Quattro.txt", "Uno Due.txt", "cinque-sei.txt"]
    cattura = capsys.readouterr()
    assert "Cinque Sei.txt -> cinque-sei.txt" in cattura.out
    assert "Tre Quattro" not in cattura.out
    assert "file in uso" in cattura.err
    assert len(chiamate) == 2
