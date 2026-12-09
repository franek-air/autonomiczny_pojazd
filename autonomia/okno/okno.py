"""Okno pygame: pętla zdarzeń i pasek z informacjami."""
import pygame

from autonomia.okno.skala import dobierz_skale
from autonomia.okno.widok_mapy import WidokMapy

MAX_SZEROKOSC = 1000  # największy obszar mapy w pikselach
MAX_WYSOKOSC = 640
PASEK = 36            # wysokość paska z tekstem pod mapą
TLO_PASKA = (225, 225, 225)
TEKST = (30, 30, 30)


def _narysuj_pasek(ekran, czcionka, tekst, szerokosc, wysokosc_mapy):
    pygame.draw.rect(ekran, TLO_PASKA, (0, wysokosc_mapy, szerokosc, PASEK))
    napis = czcionka.render(tekst, True, TEKST)
    ekran.blit(napis, (10, wysokosc_mapy + (PASEK - napis.get_height()) // 2))


def pokaz_okno(scenariusz, siatka, trasa, start, cel, dlugosc):
    """Pokazuje mapę z trasą w oknie. Zamyka się klawiszem Esc lub Q."""
    pygame.init()
    try:
        skala = dobierz_skale(scenariusz.swiat, MAX_SZEROKOSC, MAX_WYSOKOSC)
        widok = WidokMapy(scenariusz.swiat, siatka, trasa, start, cel, skala)
        szerokosc, wysokosc_mapy = widok.rozmiar
        ekran = pygame.display.set_mode((szerokosc, wysokosc_mapy + PASEK))
        pygame.display.set_caption(f"Autonomia - {scenariusz.nazwa}")
        czcionka = pygame.font.Font(None, 24)
        zegar = pygame.time.Clock()

        pokaz_margines = True
        dziala = True
        while dziala:
            for zdarzenie in pygame.event.get():
                if zdarzenie.type == pygame.QUIT:
                    dziala = False
                elif zdarzenie.type == pygame.KEYDOWN:
                    if zdarzenie.key in (pygame.K_ESCAPE, pygame.K_q):
                        dziala = False
                    elif zdarzenie.key == pygame.K_m:
                        pokaz_margines = not pokaz_margines

            widok.narysuj(ekran, pokaz_margines)
            stan = "wlaczony" if pokaz_margines else "wylaczony"
            _narysuj_pasek(
                ekran,
                czcionka,
                f"{scenariusz.nazwa}   |   dlugosc trasy: {dlugosc:.1f} m   |   "
                f"M - margines {stan}   |   Esc - wyjscie",
                szerokosc,
                wysokosc_mapy,
            )
            pygame.display.flip()
            zegar.tick(30)
    finally:
        pygame.quit()