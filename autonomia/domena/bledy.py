"""Własne wyjątki programu.

Wszystkie dziedziczą po BladAutonomii, więc kod wywołujący może złapać
dowolny błąd domenowy jednym `except BladAutonomii`.
"""


class BladAutonomii(Exception):
    """Bazowy wyjątek dla wszystkich błędów zgłaszanych przez program."""


class BladSterowania(BladAutonomii):
    """Niepoprawne sygnały sterujące (np. gaz i hamulec naraz)."""

class BladScenariusza(BladAutonomii):
    """Niepoprawne dane scenariusza (np. ujemny rozmiar bloku)"""

class BladPlanowania(BladAutonomii):
    """Błąd planowania lub siatki zajętości (np. punkt poza mapą)"""

class BrakTrasy(BladPlanowania):
    """Nie istnieje trasa ze stratu do celu"""

class BladWidoku(BladAutonomii):
    """Blad widoku graficznego (np. nieznany ksztalt bloku)"""