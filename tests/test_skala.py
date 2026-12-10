import pytest

from autonomia.domena.bledy import BladWidoku
from autonomia.domena.swiat import Swiat
from autonomia.okno.skala import Skala, dobierz_skale


def test_metry_na_piksele():
    assert Skala(20).na_piksele(1.5, 2) == (30, 40)


def test_piksele_na_metry():
    assert Skala(20).na_metry(30, 40) == (1.5, 2.0)


def test_dlugosc_na_piksele():
    assert Skala(20).dlugosc_na_piksele(2.5) == 50


@pytest.mark.parametrize("piksele_na_metr", [0, -5, float("nan")])
def test_niepoprawna_skala_zglasza_blad_widoku(piksele_na_metr):
    with pytest.raises(BladWidoku):
        Skala(piksele_na_metr)


def test_dobierz_skale_ogranicza_szerokosc():
    swiat = Swiat(szerokosc=40, wysokosc=10)
    assert dobierz_skale(swiat, 800, 800).piksele_na_metr == 20


def test_dobierz_skale_ogranicza_wysokosc():
    swiat = Swiat(szerokosc=10, wysokosc=40)
    assert dobierz_skale(swiat, 800, 400).piksele_na_metr == 10