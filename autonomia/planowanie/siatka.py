"""Siatka zajętości: świat podzielony na kwadratowe komórki."""
import math

from autonomia.domena.bledy import BladPlanowania


class SiatkaZajetosci:
    """Świat podzielony na kwadratowe komórki, z których każda jest wolna albo zajęta.

    Planista trasy działa na tej siatce, a nie na ciągłej mapie. Komórka
    (kol, wier) pokrywa x od kol * r do (kol + 1) * r i analogicznie y,
    gdzie r to rozmiar komórki. Liczba kolumn i wierszy jest zaokrąglana
    w górę.

    Komórka jest zajęta, gdy jej środek nie jest wolny w świecie (leży
    w bloku albo poza mapą). Potem zajęte obszary powiększa się o margines
    (promień robota), liczony w komórkach i zaokrąglany w górę, żeby trasa
    nie ocierała się o bloki. Powiększenie jest okrągłe, a nie kwadratowe.

    Rozmiar komórki musi być dodatni, a margines nieujemny, inaczej
    konstruktor zgłasza BladPlanowania. Obiekt jest niezmienny.
    """

    def __init__(self, swiat, rozmiar_komorki, margines=0.0):
        if not rozmiar_komorki > 0:
            raise BladPlanowania(
                f"rozmiar komorki musi byc dodatni: {rozmiar_komorki}"
            )
        if not margines >= 0:
            raise BladPlanowania(f"margines nie moze byc ujemny: {margines}")

        self._rozmiar = rozmiar_komorki
        self._szerokosc_swiata = swiat.szerokosc
        self._wysokosc_swiata = swiat.wysokosc
        self._kolumny = math.ceil(swiat.szerokosc / rozmiar_komorki)
        self._wiersze = math.ceil(swiat.wysokosc / rozmiar_komorki)

        bazowe = self._komorki_pod_blokami(swiat)
        self._zajete = self._powieksz(bazowe, margines)

    @property
    def kolumny(self):
        return self._kolumny

    @property
    def wiersze(self):
        return self._wiersze

    @property
    def rozmiar_komorki(self):
        return self._rozmiar

    def zajeta(self, kol, wier):
        """True, gdy komórka jest zajęta. Indeks poza siatką zgłasza błąd."""
        self._sprawdz_indeks(kol, wier)
        return (kol, wier) in self._zajete

    def srodek_komorki(self, kol, wier):
        """Zwraca (x, y) środka komórki w metrach."""
        self._sprawdz_indeks(kol, wier)
        return ((kol + 0.5) * self._rozmiar, (wier + 0.5) * self._rozmiar)

    def komorka_z_punktu(self, x, y):
        """Zwraca (kol, wier) komórki zawierającej punkt. Punkt poza mapą zgłasza błąd.

        Punkt na granicy dwóch komórek należy do tej o większym indeksie,
        a punkt na prawej lub dolnej krawędzi mapy do ostatniej komórki.
        """
        if not (0 <= x <= self._szerokosc_swiata and 0 <= y <= self._wysokosc_swiata):
            raise BladPlanowania(f"punkt ({x}, {y}) lezy poza mapa")
        kol = min(math.floor(x / self._rozmiar), self._kolumny - 1)
        wier = min(math.floor(y / self._rozmiar), self._wiersze - 1)
        return (kol, wier)

    def _sprawdz_indeks(self, kol, wier):
        if not (0 <= kol < self._kolumny and 0 <= wier < self._wiersze):
            raise BladPlanowania(f"komorka ({kol}, {wier}) lezy poza siatka")

    def _komorki_pod_blokami(self, swiat):
        zajete = set()
        for kol in range(self._kolumny):
            for wier in range(self._wiersze):
                x, y = self.srodek_komorki(kol, wier)
                if not swiat.jest_wolne(x, y):
                    zajete.add((kol, wier))
        return zajete

    def _powieksz(self, bazowe, margines):
        n = math.ceil(margines / self._rozmiar)
        if n == 0:
            return bazowe
        powiekszone = set()
        for kol, wier in bazowe:
            for dk in range(-n, n + 1):
                for dw in range(-n, n + 1):
                    if dk * dk + dw * dw > n * n:
                        continue
                    k, w = kol + dk, wier + dw
                    if 0 <= k < self._kolumny and 0 <= w < self._wiersze:
                        powiekszone.add((k, w))
        return powiekszone