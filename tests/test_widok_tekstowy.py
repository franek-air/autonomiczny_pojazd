from autonomia.domena.ksztalty import Prostokat
from autonomia.domena.swiat import Swiat
from autonomia.planowanie.siatka import SiatkaZajetosci
from autonomia.widok_tekstowy import narysuj_mape


def _siatka():
    """Świat 5 x 3 z jednym blokiem w komórce (2, 1)."""
    swiat = Swiat(szerokosc=5, wysokosc=3)
    swiat.dodaj_blok(Prostokat(x=2, y=1, szerokosc=1, wysokosc=1))
    return SiatkaZajetosci(swiat, rozmiar_komorki=1.0)


def test_mapa_bez_trasy_pokazuje_bloki_i_wolne_pola():
    assert narysuj_mape(_siatka()) == ".....\n..#..\n....."


def test_trasa_jest_rysowana_gwiazdkami():
    mapa = narysuj_mape(_siatka(), trasa=[(0, 0), (1, 0), (2, 0)])
    assert mapa.split("\n")[0] == "***.."


def test_start_i_cel_maja_wlasne_znaki():
    mapa = narysuj_mape(
        _siatka(), trasa=[(0, 0), (1, 0), (2, 0)], start=(0, 0), cel=(2, 0)
    )
    assert mapa.split("\n")[0] == "S*C.."