"""Interfejs wiersza poleceń."""
import argparse
import sys

from autonomia import __version__
from autonomia.domena.bledy import BladAutonomii
from autonomia.planowanie.a_gwiazdka import AGwiazdka
from autonomia.planowanie.siatka import SiatkaZajetosci
from autonomia.planowanie.trasa import dlugosc_trasy
from autonomia.widok_tekstowy import narysuj_mape
from autonomia.wczytywanie import wczytaj_scenariusz


def zbuduj_parser():
    parser = argparse.ArgumentParser(
        prog="autonomia",
        description="Symulator robota magazynowego z kamerą.",
    )
    parser.add_argument(
        "scenariusz", nargs="?", help="ścieżka do pliku scenariusza YAML"
    )
    parser.add_argument(
        "--komorka",
        type=float,
        default=0.5,
        help="rozmiar komórki siatki w metrach (domyślnie 0.5)",
    )
    parser.add_argument(
        "--margines",
        type=float,
        default=0.5,
        help="margines wokół bloków w metrach, czyli promień robota (domyślnie 0.5)",
    )
    parser.add_argument(
        "--okno",
        action="store_true",
        help="pokaż mapę z trasą w oknie graficznym zamiast w terminalu",
    )
    parser.add_argument(
        "--wersja", action="version", version=f"autonomia {__version__}"
    )
    return parser


def opisz_scenariusz(scenariusz):
    swiat = scenariusz.swiat
    return (
        f"Scenariusz: {scenariusz.nazwa}\n"
        f"Mapa: {swiat.szerokosc} x {swiat.wysokosc} m, "
        f"bloków: {len(swiat.bloki)}\n"
        f"Start: {scenariusz.start}, cel: {scenariusz.cel}"
    )


def zaplanuj_trase(scenariusz, rozmiar_komorki, margines):
    """Buduje siatkę zajętości i wyznacza trasę ze startu do celu."""
    siatka = SiatkaZajetosci(scenariusz.swiat, rozmiar_komorki, margines)
    start = siatka.komorka_z_punktu(*scenariusz.start)
    cel = siatka.komorka_z_punktu(*scenariusz.cel)
    trasa = AGwiazdka().zaplanuj(siatka, start, cel)
    return siatka, start, cel, trasa


def main(argv=None):
    """Uruchamia program. Zwraca kod wyjścia: 0 = sukces, 1 = błąd."""
    parser = zbuduj_parser()
    argumenty = parser.parse_args(argv)
    if argumenty.scenariusz is None:
        parser.print_help()
        return 0
    try:
        scenariusz = wczytaj_scenariusz(argumenty.scenariusz)
        siatka, start, cel, trasa = zaplanuj_trase(
            scenariusz, argumenty.komorka, argumenty.margines
        )
        dlugosc = dlugosc_trasy(trasa, siatka.rozmiar_komorki)
        print(opisz_scenariusz(scenariusz))
        print()
        if not argumenty.okno:
            print(narysuj_mape(siatka, trasa, start, cel))
            print()
        print(f"Długość trasy: {dlugosc:.1f} m")
        if argumenty.okno:
            # Import tutaj, żeby tryb tekstowy działał bez uruchamiania pygame.
            from autonomia.okno.okno import pokaz_okno

            pokaz_okno(scenariusz, siatka, trasa, start, cel, dlugosc)
    except BladAutonomii as blad:
        print(f"Błąd: {blad}", file=sys.stderr)
        return 1
    return 0