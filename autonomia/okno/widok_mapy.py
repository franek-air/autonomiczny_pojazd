"""Widok mapy: rysuje świat, trasę, start i cel na powierzchni pygame."""
import pygame

from autonomia.domena.bledy import BladWidoku
from autonomia.domena.ksztalty import Okrag, Prostokat

# Czerwony zostaje wolny: będzie kolorem nagłych przeszkód w kolejnych wydaniach.
TLO = (245, 245, 245)
BLOK = (110, 110, 110)
MARGINES = (205, 205, 205)
TRASA = (30, 100, 220)
START = (40, 170, 90)
CEL = (240, 140, 20)


class WidokMapy:
    """Rysuje mapę na powierzchni pygame.

    Klasa zna pygame, ale nie zna pętli zdarzeń ani okna, więc można ją
    testować na zwykłej powierzchni (pygame.Surface). Jaśniejsze komórki to
    zajętość siatki razem z marginesem. Bloki rysuje dokładnie, w ich
    prawdziwych kształtach. Nieznany kształt zgłasza BladWidoku.
    """

    def __init__(self, swiat, siatka, trasa, start, cel, skala):
        self._swiat = swiat
        self._skala = skala
        self._rozmiar = (
            skala.dlugosc_na_piksele(swiat.szerokosc),
            skala.dlugosc_na_piksele(swiat.wysokosc),
        )
        self._punkty_trasy = [self._srodek(siatka, k) for k in trasa]
        self._start = self._srodek(siatka, start)
        self._cel = self._srodek(siatka, cel)
        self._warstwa_zajetosci = self._zbuduj_warstwe(siatka)

    @property
    def rozmiar(self):
        """Rozmiar mapy w pikselach: (szerokość, wysokość)."""
        return self._rozmiar

    def narysuj(self, ekran, pokaz_margines):
        """Rysuje mapę w lewym górnym rogu powierzchni."""
        if pokaz_margines:
            ekran.blit(self._warstwa_zajetosci, (0, 0))
        else:
            pygame.draw.rect(ekran, TLO, (0, 0, *self._rozmiar))
        for blok in self._swiat.bloki:
            self._narysuj_blok(ekran, blok)
        if len(self._punkty_trasy) >= 2:
            pygame.draw.lines(ekran, TRASA, False, self._punkty_trasy, 3)
        pygame.draw.circle(ekran, START, self._start, 6)
        pygame.draw.circle(ekran, CEL, self._cel, 6)

    def _srodek(self, siatka, komorka):
        return self._skala.na_piksele(*siatka.srodek_komorki(*komorka))

    def _zbuduj_warstwe(self, siatka):
        """Rysuje raz wszystkie zajęte komórki, żeby nie robić tego co klatkę."""
        warstwa = pygame.Surface(self._rozmiar)
        warstwa.fill(TLO)
        r = siatka.rozmiar_komorki
        for kol in range(siatka.kolumny):
            for wier in range(siatka.wiersze):
                if siatka.zajeta(kol, wier):
                    x0, y0 = self._skala.na_piksele(kol * r, wier * r)
                    x1, y1 = self._skala.na_piksele((kol + 1) * r, (wier + 1) * r)
                    pygame.draw.rect(warstwa, MARGINES, (x0, y0, x1 - x0, y1 - y0))
        return warstwa

    def _narysuj_blok(self, ekran, blok):
        # Tu wolno znać konkretne kształty: to widok, a nie warstwa domenowa.
        x_min, y_min, x_max, y_max = blok.obwiednia()
        if isinstance(blok, Prostokat):
            x0, y0 = self._skala.na_piksele(x_min, y_min)
            x1, y1 = self._skala.na_piksele(x_max, y_max)
            pygame.draw.rect(ekran, BLOK, (x0, y0, x1 - x0, y1 - y0))
        elif isinstance(blok, Okrag):
            srodek = self._skala.na_piksele(blok.x, blok.y)
            promien = self._skala.dlugosc_na_piksele(blok.promien)
            pygame.draw.circle(ekran, BLOK, srodek, promien)
        else:
            raise BladWidoku(f"nie umiem narysowac ksztaltu {type(blok).__name__}")