"""Interfejs wiersza poleceń."""
import argparse
import sys

from autonomia import __version__
from autonomia.domena.bledy import BladAutonomii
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


def main(argv=None):
    """Uruchamia program. Zwraca kod wyjścia: 0 = sukces, 1 = błąd."""
    parser = zbuduj_parser()
    argumenty = parser.parse_args(argv)
    if argumenty.scenariusz is None:
        parser.print_help()
        return 0
    try:
        scenariusz = wczytaj_scenariusz(argumenty.scenariusz)
    except BladAutonomii as blad:
        print(f"Błąd: {blad}", file=sys.stderr)
        return 1
    print(opisz_scenariusz(scenariusz))
    return 0