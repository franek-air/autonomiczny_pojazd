import pygame
import pytest

from autonomia.domena.bledy import BladWidoku
from autonomia.domena.ksztalty import Ksztalt, Okrag, Prostokat
from autonomia.domena.swiat import Swiat
from autonomia.okno.skala import Skala
from autonomia.okno.widok_mapy import (
    BLOK, CEL, MARGINES, START, TLO, TRASA, WidokMapy,
)
from autonomia.planowanie.siatka import SiatkaZajetosci


def _kolor(ekran, x, y):
    return tuple(ekran.get_at((x, y)))[:3]


def _widok(swiat=None):
    """Świat 10 x 6 przy 10 px/m, blok w x 4-6 i y 2-4, trasa wzdłuż górnego wiersza."""
    if swiat is None:
        swiat = Swiat(10, 6)
        swiat.dodaj_blok(Prostokat(x=4, y=2, szerokosc=2, wysokosc=2))
    siatka = SiatkaZajetosci(swiat, rozmiar_komorki=1.0, margines=1.0)
    trasa = [(0, 0), (1, 0), (2, 0), (3, 0)]
    return WidokMapy(swiat, siatka, trasa, (0, 0), (3, 0), Skala(10))


def test_rozmiar_widoku_wynika_z_rozmiaru_swiata_i_skali():
    assert _widok().rozmiar == (100, 60)


def test_prostokat_jest_rysowany_na_szaro():
    ekran = pygame.Surface((100, 60))
    _widok().narysuj(ekran, pokaz_margines=False)
    assert _kolor(ekran, 50, 30) == BLOK


def test_okrag_jest_rysowany_na_szaro():
    swiat = Swiat(10, 6)
    swiat.dodaj_blok(Okrag(x=5, y=3, promien=1))
    ekran = pygame.Surface((100, 60))
    _widok(swiat).narysuj(ekran, pokaz_margines=False)
    assert _kolor(ekran, 50, 30) == BLOK


def test_trasa_jest_rysowana_miedzy_srodkami_komorek():
    ekran = pygame.Surface((100, 60))
    _widok().narysuj(ekran, pokaz_margines=False)
    assert _kolor(ekran, 20, 5) == TRASA


def test_start_i_cel_maja_wlasne_kolory():
    ekran = pygame.Surface((100, 60))
    _widok().narysuj(ekran, pokaz_margines=False)
    assert _kolor(ekran, 5, 5) == START
    assert _kolor(ekran, 35, 5) == CEL


def test_margines_jest_widoczny_tylko_na_zyczenie():
    ekran = pygame.Surface((100, 60))
    widok = _widok()
    widok.narysuj(ekran, pokaz_margines=True)
    assert _kolor(ekran, 35, 25) == MARGINES
    widok.narysuj(ekran, pokaz_margines=False)
    assert _kolor(ekran, 35, 25) == TLO


def test_wolne_pole_ma_kolor_tla():
    ekran = pygame.Surface((100, 60))
    _widok().narysuj(ekran, pokaz_margines=True)
    assert _kolor(ekran, 90, 55) == TLO


class _Trojkat(Ksztalt):
    def zawiera_punkt(self, px, py):
        return False

    def obwiednia(self):
        return (1, 1, 2, 2)


def test_nieznany_ksztalt_zglasza_blad_widoku():
    swiat = Swiat(10, 6)
    swiat.dodaj_blok(_Trojkat())
    with pytest.raises(BladWidoku):
        _widok(swiat).narysuj(pygame.Surface((100, 60)), pokaz_margines=False)