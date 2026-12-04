import pytest

from autonomia.domena.bledy import BladPlanowania, BrakTrasy
from autonomia.domena.ksztalty import Prostokat
from autonomia.domena.swiat import Swiat
from autonomia.planowanie.a_gwiazdka import AGwiazdka
from autonomia.planowanie.planista import Planista
from autonomia.planowanie.siatka import SiatkaZajetosci


def _siatka(bloki=(), szerokosc=10, wysokosc=6):
    swiat = Swiat(szerokosc, wysokosc)
    for blok in bloki:
        swiat.dodaj_blok(blok)
    return SiatkaZajetosci(swiat, rozmiar_komorki=1.0)


def test_klasy_abstrakcyjnej_nie_da_sie_utowrzyc():
    with pytest.raises(TypeError):
        Planista()


def test_trasa_po_prostej_na_pustej_siatce():
    trasa = AGwiazdka().zaplanuj(_siatka(), (0, 0), (3, 0))
    assert trasa == [(0, 0), (1, 0), (2, 0), (3, 0)]


def test_start_taki_sam_jak_cel():
    trasa = AGwiazdka().zaplanuj(_siatka(), (2, 2), (2, 2))
    assert trasa == [(2, 2)]


def test_skosy_sa_tansze_niz_ruchy_proste():
    trasa = AGwiazdka().zaplanuj(_siatka(), (0, 0), (3, 3))
    assert len(trasa) == 4


def test_poprawnosc_trasy():
    trasa = AGwiazdka().zaplanuj(_siatka(), (0, 0), (3, 3))

    assert trasa[0] == (0, 0)
    assert trasa[-1] == (3, 3)

    for i in range(len(trasa) - 1):
        x1, y1 = trasa[i]
        x2, y2 = trasa[i + 1]
        assert abs(x1 - x2) <= 1
        assert abs(y1 - y2) <= 1


def test_obejscie_bloku():
    przeszkoda = Prostokat(x=4, y=0, szerokosc=1, wysokosc=5)
    siatka = _siatka(bloki=[przeszkoda])
    trasa = AGwiazdka().zaplanuj(siatka, (0, 0), (9, 0))
    assert len(trasa) > 0
    assert all(not siatka.zajeta(komorka) for komorka in trasa)


def test_brak_drogi_rzuca_wyjatek():
    sciana = Prostokat(x=4, y=0, szerokosc=1, wysokosc=6)
    siatka = _siatka(bloki=[sciana])

    with pytest.raises(BrakTrasy):
        AGwiazdka().zaplanuj(siatka, (0, 0), (9, 0))


def test_start_w_zajetej_komorce_rzuca_blad():
    sciana = Prostokat(x=4, y=0, szerokosc=1, wysokosc=6)
    siatka = _siatka(bloki=[sciana])

    with pytest.raises(BladPlanowania):
        AGwiazdka().zaplanuj(siatka, (4, 2), (9, 0))


def test_cel_w_zajetej_komorce_rzuca_blad():
    sciana = Prostokat(x=4, y=0, szerokosc=1, wysokosc=6)
    siatka = _siatka(bloki=[sciana])

    with pytest.raises(BladPlanowania):
        AGwiazdka().zaplanuj(siatka, (0, 0), (4, 2))


def test_komorka_poza_siatka_rzuca_blad():
    siatka = _siatka()

    with pytest.raises(BladPlanowania):
        AGwiazdka().zaplanuj(siatka, (10, 0), (0, 0))

    with pytest.raises(BladPlanowania):
        AGwiazdka().zaplanuj(siatka, (0, 0), (10, 0))


def test_brak_przecinania_rogow():
    bloki = [
        Prostokat(x=3, y=2, szerokosc=1, wysokosc=1),
        Prostokat(x=4, y=3, szerokosc=1, wysokosc=1),
    ]
    siatka = _siatka(bloki=bloki)
    trasa = AGwiazdka().zaplanuj(siatka, (3, 3), (4, 2))

    assert len(trasa) > 0

    for a, b in zip(trasa, trasa[1:]):
        krok_skosny = a[0] != b[0] and a[1] != b[1]
        if krok_skosny:
            assert not siatka.zajeta((a[0], b[1]))
            assert not siatka.zajeta((b[0], a[1]))



