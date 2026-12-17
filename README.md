# Autonomia: robot magazynowy z kamerą

Symulator robota 2D poruszającego się po magazynie. Robot zna układ hali
(szare regały, ściany i słupy), a docelowo będzie reagował na nagłe przeszkody
widziane wyłącznie przez kamerę. Program wczytuje scenariusz z pliku YAML,
wyznacza najkrótszą trasę algorytmem A* i pokazuje ją w terminalu albo w oknie
graficznym.

> **Wersja v0.1.0:** planowanie optymalnej trasy w znanym świecie.
> Kolejne wydania dodadzą jazdę robota z jawnym sterowaniem gaz/hamulec
> (v0.2.0) oraz kamerę i nagłe przeszkody (v1.0.0), zob. [plan wydań](#plan-wydań).

## Spis treści

1. [Funkcje](#funkcje)
2. [Platforma i uruchomienie](#platforma-i-uruchomienie)
3. [Budowanie ze źródeł i testy](#budowanie-ze-źródeł-i-testy)
4. [Format scenariusza](#format-scenariusza)
5. [Architektura i diagram klas](#architektura-i-diagram-klas)
6. [Mapa koncepcji obiektowych](#mapa-koncepcji-obiektowych)
7. [Rejestr użycia LLM](#rejestr-użycia-llm)
8. [Plan wydań](#plan-wydań)

## Funkcje

- wczytywanie scenariusza z YAML: rozmiar mapy, szare bloki (prostokąty i okręgi), start i cel
- siatka zajętości z marginesem wokół bloków (promień robota)
- planowanie najkrótszej trasy algorytmem A* (ruch w 8 kierunkach, bez przecinania rogów bloków)
- wynik w terminalu (mapa tekstowa) lub w oknie pygame (opcja `--okno`)
- czytelne komunikaty błędów zamiast zrzutów wyjątków (zły plik, blok poza mapą, brak trasy)

## Platforma i uruchomienie

Paczki wydania budowane są automatycznie dla trzech systemów:

| System | Plik |
|---|---|
| macOS (Apple Silicon) | `autonomia-vX.Y.Z-macos-arm64.tar.gz` |
| Linux (x86-64) | `autonomia-vX.Y.Z-linux-x86_64.tar.gz` |
| Windows (x86-64) | `autonomia-vX.Y.Z-windows-x86_64.zip` |

Uruchomienie z paczki sprawdzono ręcznie na macOS. Pozostałe paczki są budowane
i testowane przez pipeline, ale nie uruchamiałem ich ręcznie.

Pobierz archiwum z zakładki *Releases*, rozpakuj i uruchom (macOS/Linux):

```bash
tar -xzf autonomia-vX.Y.Z-macos-arm64.tar.gz
cd autonomia-vX.Y.Z-macos-arm64
xattr -dr com.apple.quarantine .     # tylko macOS, patrz niżej
./autonomia scenarios/magazyn_01.yaml --okno
```

Na macOS program jest niepodpisany, więc system blokuje pierwsze uruchomienie.
Polecenie `xattr` zdejmuje blokadę. Na Windowsie uruchom `autonomia.exe` z
katalogu rozpakowanego archiwum.

Opcje programu:

| Opcja | Znaczenie |
|---|---|
| `--okno` | pokaż mapę w oknie graficznym (klawisz `M` włącza i wyłącza margines, `Esc` zamyka) |
| `--komorka M` | rozmiar komórki siatki w metrach (domyślnie 0.5) |
| `--margines M` | margines wokół bloków w metrach, czyli promień robota (domyślnie 0.5) |
| `--wersja` | wypisuje numer wersji |

Kody wyjścia: `0` sukces, `1` błąd (komunikat na stderr).

## Budowanie ze źródeł i testy

Wymagany Python 3.10 lub nowszy.

```bash
git clone <adres-repozytorium>
cd <katalog-repozytorium>
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python -m autonomia scenarios/magazyn_01.yaml --okno    # uruchomienie
pytest                                                  # testy jednostkowe
```

Paczkę wykonywalną buduje pipeline (`.github/workflows/release.yml`) po
wypchnięciu tagu `vX.Y.Z`. Lokalnie: `pyinstaller --onefile --name autonomia run.py`.

Pipeline testów (`.github/workflows/test.yml`) uruchamia `pytest` przy każdym
pushu do gałęzi `main`.

## Format scenariusza

Przykład: [`scenarios/magazyn_01.yaml`](scenarios/magazyn_01.yaml). Układ
współrzędnych: (0, 0) to lewy górny róg, `x` rośnie w prawo, `y` w dół,
jednostki to metry.

- `nazwa`: nazwa scenariusza
- `swiat`: `szerokosc` i `wysokosc` mapy
- `szare_bloki`: lista bloków znanych robotowi, każdy z polem `typ`:
  `prostokat` (`x`, `y`, `szerokosc`, `wysokosc`, gdzie `x`, `y` to lewy górny róg)
  lub `okrag` (`x`, `y`, `promien`, gdzie `x`, `y` to środek)
- `robot`: punkty `start` i `cel` (`x`, `y`), które muszą leżeć na wolnym polu mapy

## Architektura i diagram klas

Przepływ danych:

```
plik YAML -> Scenariusz (Swiat + start + cel) -> SiatkaZajetosci -> AGwiazdka -> trasa -> widok
```

Warstwa domenowa (`autonomia/domena/`) nie zależy od grafiki. Okno pygame
(`autonomia/okno/`) tylko rysuje wyniki.

```mermaid
classDiagram
    class Ksztalt {
        <<abstract>>
        +zawiera_punkt(px, py) bool
        +obwiednia() tuple
    }
    class Prostokat
    class Okrag
    class Swiat {
        +szerokosc
        +wysokosc
        +bloki
        +dodaj_blok(ksztalt)
        +jest_wolne(px, py) bool
    }
    class Scenariusz {
        +nazwa
        +swiat
        +start
        +cel
    }
    class SiatkaZajetosci {
        +kolumny
        +wiersze
        +zajeta(kol, wier) bool
        +komorka_z_punktu(x, y)
        +srodek_komorki(kol, wier)
    }
    class Planista {
        <<abstract>>
        +zaplanuj(siatka, start, cel) list
    }
    class AGwiazdka
    class Skala
    class WidokMapy {
        +narysuj(ekran, pokaz_margines)
    }
    class Sterowanie {
        +gaz
        +hamulec
        +omega
    }

    Ksztalt <|-- Prostokat
    Ksztalt <|-- Okrag
    Planista <|-- AGwiazdka
    Swiat "1" *-- "*" Ksztalt
    Scenariusz *-- Swiat
    SiatkaZajetosci ..> Swiat : uzywa
    AGwiazdka ..> SiatkaZajetosci : uzywa
    WidokMapy ..> SiatkaZajetosci : uzywa
    WidokMapy ..> Skala : uzywa
```

Klasa `Sterowanie` (sygnały gaz, hamulec i prędkość kątowa) jest gotowa i
przetestowana, ale zostanie użyta dopiero w v0.2.0, gdy robot zacznie jechać.

Hierarchia wyjątków:

```mermaid
classDiagram
    Exception <|-- BladAutonomii
    BladAutonomii <|-- BladSterowania
    BladAutonomii <|-- BladScenariusza
    BladAutonomii <|-- BladPlanowania
    BladAutonomii <|-- BladWidoku
    BladPlanowania <|-- BrakTrasy
```

## Mapa koncepcji obiektowych

| Koncepcja | Klasy i pliki | Uzasadnienie |
|---|---|---|
| Hermetyzacja | `Swiat` (`domena/swiat.py`), `Prostokat`, `Okrag` (`domena/ksztalty.py`), `SiatkaZajetosci` (`planowanie/siatka.py`) | Stan jest prywatny, a obiekty są niezmienne lub zmieniane tylko przez metody z walidacją. `Swiat` oddaje bloki jako krotkę, więc nowy blok da się dodać tylko przez `dodaj_blok`, która sprawdza, czy mieści się w mapie |
| Abstrakcja | `Ksztalt` (`domena/ksztalty.py`), `Planista` (`planowanie/planista.py`) | `Swiat` i siatka znają tylko wspólny typ kształtu, a reszta programu tylko kontrakt planisty. Nowy kształt albo algorytm nie wymaga zmian w pozostałym kodzie |
| Dziedziczenie | `Ksztalt` -> `Prostokat`, `Okrag`; `BladAutonomii` -> pięć wyjątków (`domena/bledy.py`) | Wspólny kontrakt kształtów z różną geometrią. Wspólna baza wyjątków pozwala `cli.py` obsłużyć każdy błąd domenowy jednym `except` |
| Polimorfizm | `Swiat.jest_wolne` i `Swiat.dodaj_blok` (`domena/swiat.py`) | Metody wołają `zawiera_punkt` i `obwiednia` na dowolnym bloku i nie sprawdzają, czy to prostokąt, czy okrąg |
| Kompozycja | `Swiat` składa się z `Ksztalt`, `Scenariusz` zawiera `Swiat` (`domena/scenariusz.py`) | Świat nie jest rodzajem kształtu, tylko się z nich składa. Scenariusz to świat z dodanym startem i celem |
| Obsługa błędów | `BladAutonomii`, `BladScenariusza`, `BladPlanowania`, `BrakTrasy`, `BladWidoku` (`domena/bledy.py`); `wczytywanie.py`, `cli.py` | Błędy danych i planowania mają własne typy. `wczytywanie.py` zamienia błędy pliku na `BladScenariusza`, a `cli.py` wypisuje komunikat i kończy program kodem 1 |

## Rejestr użycia LLM

## Rejestr użycia LLM

Narzędzie: Claude. Wszystko uruchamiałem i sprawdzałem testami oraz ręcznie
(terminal i okno).

| Plik / fragment | Narzędzie | Do czego użyto i jak zweryfikowano |
|---|---|---|
| wczytywanie scenariusza z YAML (`wczytywanie.py`, `domena/scenariusz.py`) | Claude | kod wygenerowany i wklejony bez zmian; sprawdzony testami i uruchomieniem na `magazyn_01` |
| planowanie trasy A* (`planowanie/a_gwiazdka.py`, `planista.py`, `siatka.py`, `trasa.py`) | Claude | kod wygenerowany i wklejony bez zmian; testy A* napisałem samodzielnie według listy przypadków od Claude |
| interfejs i widok (`cli.py`, `widok_tekstowy.py`, `okno/`) oraz ich testy | Claude | kod i testy wygenerowane i wklejone bez zmian; sprawdzone testami i ręcznie |
| CI/CD i konfiguracja (`.github/workflows/`, `run.py`, `pyproject.toml`, `.gitignore`) | Claude | pliki wygenerowane; błędy składni z wklejenia poprawiłem sam; sprawdzone próbnym wydaniem |
| `README.md` | Claude | treść wygenerowana; sprawdziłem jej zgodność z kodem |

## Plan wydań

| Wersja | Zakres | Status |
|---|---|---|
| v0.1.0 | wczytywanie scenariusza, siatka zajętości, planowanie trasy A*, widok tekstowy i okno | gotowe |
| v0.1.1 | to samo co v0.1.0, zbudowane ponownie przez pipeline (wydanie dla prowadzącego) | gotowe |
| v0.2.0 | model robota, regulatory z jawnym gazem i hamulcem, jazda po trasie, czerwone przeszkody wykrywane przy zetknięciu, nadzorca (automat stanów) | planowane |
| v1.0.0 | kamera i wykrywanie przeszkód z odległości, droga hamowania, skanowanie, rejestrator, dokumentacja końcowa | planowane |