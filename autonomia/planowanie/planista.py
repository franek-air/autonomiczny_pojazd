"""Planista tras: wspólny typ algorytmów wyznaczających drogę po siatce."""
from abc import ABC, abstractmethod


class Planista(ABC):
    """Wspólny typ bazowy algorytmów planowania trasy po siatce zajętości.

    Klasa abstrakcyjna: nie tworzy się jej obiektów, tylko obiekty klas
    pochodnych (np. AGwiazdka). Każdy planista musi umieć wyznaczyć trasę
    ze startu do celu. Dzięki temu reszta programu korzysta tylko z typu
    Planista i można podmienić algorytm bez zmian w pozostałym kodzie.
    """

    @abstractmethod
    def zaplanuj(self, siatka, start, cel):
        """Zwraca trasę jako listę komórek (kol, wier) od startu do celu włącznie.

        Start i cel to komórki siatki. Gdy któraś jest zajęta lub leży poza
        siatką, zgłasza BladPlanowania. Gdy nie istnieje droga ze startu
        do celu, zgłasza BrakTrasy.
        """
        