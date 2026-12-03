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