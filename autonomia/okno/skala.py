"""Przeliczanie współrzędnych świata (metry) na piksele okna."""
from autonomia.domena.bledy import BladWidoku


class Skala:
    """Przelicza metry na piksele i z powrotem.

    Oś y rośnie w dół zarówno w świecie, jak i w oknie, więc niczego nie
    trzeba odwracać. Liczba pikseli na metr musi być dodatnia, inaczej
    konstruktor zgłasza BladWidoku. Obiekt jest niezmienny.
    """

    def __init__(self, piksele_na_metr):
        if not piksele_na_metr > 0:
            raise BladWidoku(f"skala musi byc dodatnia: {piksele_na_metr}")
        self._piksele_na_metr = piksele_na_metr

    @property
    def piksele_na_metr(self):
        return self._piksele_na_metr

    def na_piksele(self, x, y):
        """Zwraca (px, py) dla punktu (x, y) podanego w metrach."""
        return (round(x * self._piksele_na_metr), round(y * self._piksele_na_metr))

    def na_metry(self, px, py):
        """Zwraca (x, y) w metrach dla punktu (px, py) podanego w pikselach."""
        return (px / self._piksele_na_metr, py / self._piksele_na_metr)

    def dlugosc_na_piksele(self, metry):
        return round(metry * self._piksele_na_metr)


def dobierz_skale(swiat, max_szerokosc_px, max_wysokosc_px):
    """Zwraca największą skalę, przy której cały świat mieści się w oknie."""
    return Skala(
        min(max_szerokosc_px / swiat.szerokosc, max_wysokosc_px / swiat.wysokosc)
    )