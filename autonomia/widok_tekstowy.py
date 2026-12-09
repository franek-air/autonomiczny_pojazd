"""Widok tekstowy: mapa zajętości z narysowaną trasą."""


def narysuj_mape(siatka, trasa=(), start=None, cel=None):
    """Zwraca mapę jako tekst.

    Znaki: # komórka zajęta, . wolna, * trasa, S start, C cel.
    Pierwszy wiersz tekstu to górny wiersz mapy (y rośnie w dół).
    """
    znaki = [
        ["#" if siatka.zajeta(kol, wier) else "." for kol in range(siatka.kolumny)]
        for wier in range(siatka.wiersze)
    ]
    for kol, wier in trasa:
        znaki[wier][kol] = "*"
    if start is not None:
        znaki[start[1]][start[0]] = "S"
    if cel is not None:
        znaki[cel[1]][cel[0]] = "C"
    return "\n".join("".join(wiersz) for wiersz in znaki)