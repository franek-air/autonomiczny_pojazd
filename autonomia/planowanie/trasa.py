"""Obliczenia na trasie wyznaczonej przez planistę."""
import math


def dlugosc_trasy(trasa, rozmiar_komorki):
    """Zwraca długość trasy w metrach.

    Trasa to lista komórek (kol, wier). Krok prosty ma długość jednej
    komórki, a skośny pierwiastek z dwóch komórek.
    """
    dlugosc_w_komorkach = 0.0
    for a, b in zip(trasa, trasa[1:]):
        dlugosc_w_komorkach += math.hypot(b[0] - a[0], b[1] - a[1])
    return dlugosc_w_komorkach * rozmiar_komorki