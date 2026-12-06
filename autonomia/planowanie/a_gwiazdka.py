"""Planista A*: najkrótsza trasa po siatce zajętości."""
import heapq
import math

from autonomia.domena.bledy import BladPlanowania, BrakTrasy
from autonomia.planowanie.planista import Planista

_PIERWIASTEK_Z_DWOCH = math.sqrt(2)

# Przesunięcia (kolumny, wiersze): cztery proste i cztery skośne.
_RUCHY = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


class AGwiazdka(Planista):
    """Planista A*: znajduje najkrótszą trasę po siatce zajętości.

    Robot porusza się w ośmiu kierunkach. Ruch prosty kosztuje 1, a skośny
    pierwiastek z dwóch. Ruch skośny jest dozwolony tylko wtedy, gdy obie
    komórki sąsiadujące z nim bokiem są wolne, więc trasa nie przecina rogów
    bloków.

    Algorytm zawsze rozwija komórkę o najmniejszej wartości f = g + h, gdzie
    g to koszt dotychczasowej drogi, a h to oszacowanie reszty (heurystyka
    oktylna). Heurystyka nigdy nie przeszacowuje rzeczywistego kosztu, więc
    pierwsza znaleziona trasa jest najkrótsza.
    """

    def zaplanuj(self, siatka, start, cel):
        self._sprawdz_punkt(siatka, start, "start")
        self._sprawdz_punkt(siatka, cel, "cel")
        if start == cel:
            return [start]

        kolejka = [(self._heurystyka(start, cel), start)]  # (priorytet f, komórka)
        koszt = {start: 0.0}  # najmniejszy znany koszt dojścia do komórki (g)
        poprzednik = {}  # skąd doszliśmy do komórki
        odwiedzone = set()  # komórki już rozwinięte

        while kolejka:
            _, obecna = heapq.heappop(kolejka)
            if obecna in odwiedzone:
                continue
            if obecna == cel:
                return self._odtworz_trase(poprzednik, cel)
            odwiedzone.add(obecna)

            for sasiad, koszt_ruchu in self._sasiedzi(siatka, obecna):
                nowy_koszt = koszt[obecna] + koszt_ruchu
                if sasiad not in koszt or nowy_koszt < koszt[sasiad]:
                    koszt[sasiad] = nowy_koszt
                    poprzednik[sasiad] = obecna
                    priorytet = nowy_koszt + self._heurystyka(sasiad, cel)
                    heapq.heappush(kolejka, (priorytet, sasiad))

        raise BrakTrasy(f"nie istnieje trasa z {start} do {cel}")

    def _sprawdz_punkt(self, siatka, komorka, opis):
        # zajeta() samo zgłasza BladPlanowania dla komórki poza siatką
        if siatka.zajeta(*komorka):
            raise BladPlanowania(f"{opis} {komorka} lezy w zajetej komorce")

    def _heurystyka(self, a, b):
        """Oszacowanie kosztu z a do b: tyle by kosztowała droga bez przeszkód."""
        dk = abs(a[0] - b[0])
        dw = abs(a[1] - b[1])
        return max(dk, dw) + (_PIERWIASTEK_Z_DWOCH - 1) * min(dk, dw)

    def _sasiedzi(self, siatka, komorka):
        """Zwraca listę par (sasiad, koszt_ruchu) dozwolonych ruchów z komórki."""
        kol, wier = komorka
        wynik = []
        for dk, dw in _RUCHY:
            k, w = kol + dk, wier + dw
            if not (0 <= k < siatka.kolumny and 0 <= w < siatka.wiersze):
                continue
            if siatka.zajeta(k, w):
                continue
            if dk != 0 and dw != 0:
                # ruch skośny: komórki "po bokach" też muszą być wolne
                if siatka.zajeta(kol + dk, wier) or siatka.zajeta(kol, wier + dw):
                    continue
                wynik.append(((k, w), _PIERWIASTEK_Z_DWOCH))
            else:
                wynik.append(((k, w), 1.0))
        return wynik

    def _odtworz_trase(self, poprzednik, cel):
        """Cofa się od celu po słowniku poprzedników aż do startu."""
        trasa = [cel]
        while trasa[-1] in poprzednik:
            trasa.append(poprzednik[trasa[-1]])
        trasa.reverse()
        return trasa