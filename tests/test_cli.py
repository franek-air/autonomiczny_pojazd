from pathlib import Path

import pytest

from autonomia import __version__
from autonomia.cli import main

PRZYKLAD = Path(__file__).parent.parent / "scenarios" / "magazyn_01.yaml"


def test_flaga_wersja_wypisuje_wersje(capsys):
    with pytest.raises(SystemExit) as wyjscie:
        main(["--wersja"])
    assert wyjscie.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_bez_argumentow_wypisuje_pomoc(capsys):
    assert main([]) == 0
    assert "autonomia" in capsys.readouterr().out


def test_poprawny_scenariusz_wypisuje_podsumowanie(capsys):
    assert main([str(PRZYKLAD)]) == 0
    wyjscie = capsys.readouterr().out
    assert "magazyn_01" in wyjscie
    assert "40" in wyjscie


def test_brak_pliku_zwraca_kod_bledu(capsys, tmp_path):
    assert main([str(tmp_path / "nie_ma.yaml")]) == 1
    assert "Błąd" in capsys.readouterr().err


def test_scenariusz_wypisuje_mape_i_dlugosc_trasy(capsys):
    assert main([str(PRZYKLAD)]) == 0
    wyjscie = capsys.readouterr().out
    assert "Długość trasy" in wyjscie
    assert "*" in wyjscie


def test_brak_trasy_zwraca_kod_bledu(capsys, tmp_path):
    plik = tmp_path / "sciana.yaml"
    plik.write_text(
        "nazwa: sciana\n"
        "swiat: {szerokosc: 10, wysokosc: 6}\n"
        "szare_bloki:\n"
        "  - {typ: prostokat, x: 4, y: 0, szerokosc: 1, wysokosc: 6}\n"
        "robot:\n"
        "  start: {x: 1, y: 3}\n"
        "  cel: {x: 8, y: 3}\n",
        encoding="utf-8",
    )
    assert main([str(plik), "--komorka", "1", "--margines", "0"]) == 1
    assert "Błąd" in capsys.readouterr().err


def test_flaga_okno_wywoluje_okno(monkeypatch, capsys):
    wywolania = []
    monkeypatch.setattr(
        "autonomia.okno.okno.pokaz_okno", lambda *argumenty: wywolania.append(argumenty)
    )
    assert main([str(PRZYKLAD), "--okno"]) == 0
    assert len(wywolania) == 1
    assert "Długość trasy" in capsys.readouterr().out