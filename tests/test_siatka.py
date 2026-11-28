import pytest

from autonomia.domena.bledy import BladPlanowania
from autonomia.domena.ksztalty import Okrag, Prostokat
from autonomia.domena.swiat import Swiat
from autonomia.planowanie.siatka import SiatkaZajetosci


def _swiat_z_regalem():
    """Świat 10 x 6 z jednym regałem zajmującym x od 4 do 6 i y od 2 do 4."""
    swiat = Swiat(szerokosc=10, wysokosc=6)
    swiat.dodaj_blok(Prostokat(x=4, y=2, szerokosc=2, wysokosc=2))
    return swiat


def test_wymiary_siatki_przy_komorce_jeden_metr():
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0)
    assert siatka.kolumny == 10
    assert siatka.wiersze == 6


def test_wymiary_siatki_sa_zaokraglane_w_gore():
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=4.0)
    assert siatka.kolumny == 3
    assert siatka.wiersze == 2


def test_pusty_swiat_ma_wszystkie_komorki_wolne():
    siatka = SiatkaZajetosci(Swiat(szerokosc=10, wysokosc=6), rozmiar_komorki=1.0)
    for kol in range(siatka.kolumny):
        for wier in range(siatka.wiersze):
            assert not siatka.zajeta(kol, wier)


def test_komorki_pod_prostokatem_sa_zajete():
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0)
    assert siatka.zajeta(4, 2)
    assert siatka.zajeta(5, 3)
    assert not siatka.zajeta(3, 2)


def test_komorki_pod_okregiem_sa_zajete():
    swiat = Swiat(szerokosc=10, wysokosc=6)
    swiat.dodaj_blok(Okrag(x=5, y=3, promien=1.2))
    siatka = SiatkaZajetosci(swiat, rozmiar_komorki=1.0)
    assert siatka.zajeta(5, 3)
    assert not siatka.zajeta(7, 3)


def test_margines_powieksza_zajete_obszary():
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0, margines=1.0)
    assert siatka.zajeta(3, 2)
    assert not siatka.zajeta(2, 2)


def test_margines_nie_zajmuje_przekatnej_poza_promieniem():
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0, margines=1.0)
    assert not siatka.zajeta(3, 1)


def test_komorka_z_punktu_w_srodku_komorki():
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0)
    assert siatka.komorka_z_punktu(4.5, 2.5) == (4, 2)


def test_punkt_na_granicy_komorek_nalezy_do_nastepnej():
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0)
    assert siatka.komorka_z_punktu(4.0, 2.0) == (4, 2)


def test_punkt_na_prawej_i_dolnej_krawedzi_mapy_nalezy_do_ostatniej_komorki():
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0)
    assert siatka.komorka_z_punktu(10, 6) == (9, 5)


@pytest.mark.parametrize("x, y", [(11, 3), (-0.1, 3), (3, 7), (3, -0.1)])
def test_punkt_poza_mapa_zglasza_blad_planowania(x, y):
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0)
    with pytest.raises(BladPlanowania):
        siatka.komorka_z_punktu(x, y)


def test_srodek_komorki():
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0)
    assert siatka.srodek_komorki(4, 2) == (4.5, 2.5)


@pytest.mark.parametrize("kol, wier", [(10, 0), (-1, 0), (0, 6), (0, -1)])
def test_indeks_poza_siatka_zglasza_blad_planowania(kol, wier):
    siatka = SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=1.0)
    with pytest.raises(BladPlanowania):
        siatka.zajeta(kol, wier)


@pytest.mark.parametrize("rozmiar, margines", [(0, 0.0), (-1.0, 0.0), (1.0, -0.5)])
def test_niepoprawne_parametry_siatki_zglaszaja_blad_planowania(rozmiar, margines):
    with pytest.raises(BladPlanowania):
        SiatkaZajetosci(_swiat_z_regalem(), rozmiar_komorki=rozmiar, margines=margines)