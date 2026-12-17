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

Narzędzie: Claude. Każdy commit z kodem lub treścią od LLM ma w opisie stopkę
`LLM: Claude; ...`. Wszystkie testy uruchamiałem lokalnie, a program ręcznie
(terminal i okno).

| Plik / fragment | Narzędzie | Do czego użyto i jak zweryfikowano |
|---|---|---|
| `.gitignore`, `pyproject.toml` | Claude | zawartość podana przez Claude i wklejona bez zmian (zależności dopisane według instrukcji); sprawdzone instalacją i uruchomieniem testów |
| `domena/bledy.py` | Claude | hierarchia i pierwsze wyjątki podane przez Claude; pozostałe wyjątki napisałem samodzielnie |
| `domena/sterowanie.py`, `test_sterowanie.py` | Claude | zakres testów i szkielet klasy podane przez Claude; testy, walidację i `__repr__` napisałem samodzielnie; docstring i test `__repr__` wygenerowane (docstring lekko zmieniłem) |
| `domena/ksztalty.py` (`Ksztalt`, `Prostokat`, `Okrag`), `test_ksztalty.py` | Claude | szkielety, wskazówki i docstringi od Claude; klasy i testy napisałem samodzielnie; Claude wskazał błąd w `zawiera_punkt` (porównanie osi y), poprawiłem go i dopisałem test |
| `domena/swiat.py` | Claude | szkielet, wskazówki i docstring od Claude; metody napisałem samodzielnie; Claude wskazał błędy w `dodaj_blok` (porównanie krotek, priorytet `not`, `append` na krotce), poprawiłem je |
| `test_swiat.py`, `test_siatka.py`, `test_scenariusz.py`, `test_wczytywanie.py` | Claude | testy wygenerowane przez Claude, wklejone bez zmian; sprawdzone uruchomieniem |
| `test_a_gwiazdka.py` | Claude | zakres przypadków i test wzorcowy podane przez Claude; resztę napisałem samodzielnie; Claude poprawił wywołania `zajeta` i literówkę |
| `domena/scenariusz.py`, `wczytywanie.py`, `planowanie/siatka.py`, `planowanie/planista.py`, `planowanie/a_gwiazdka.py`, `planowanie/trasa.py` | Claude | kod i docstringi wygenerowane i wklejone bez zmian; zweryfikowane testami jednostkowymi i uruchomieniem na scenariuszu `magazyn_01` |
| `cli.py`, `widok_tekstowy.py`, `okno/*`, `test_cli.py`, `test_trasa.py`, `test_widok_*.py`, `test_skala.py` | Claude | kod i testy wygenerowane i wklejone bez zmian; sprawdzone testami oraz ręcznie (terminal, okno pygame) |
| `.github/workflows/*.yml`, `run.py`, `__main__.py` | Claude | pliki wygenerowane; błędy składni z wklejenia poprawiłem samodzielnie; sprawdzone próbnym wydaniem i budowaniem paczki |
| `README.md` | Claude | treść wygenerowana, sprawdziłem jej zgodność z kodem |

## Plan wydań

| Wersja | Zakres | Status |
|---|---|---|
| v0.1.0 | wczytywanie scenariusza, siatka zajętości, planowanie trasy A*, widok tekstowy i okno | gotowe |
| v0.2.0 | model robota, regulatory z jawnym gazem i hamulcem, jazda po trasie, czerwone przeszkody wykrywane przy zetknięciu, nadzorca (automat stanów) | planowane |
| v1.0.0 | kamera i wykrywanie przeszkód z odległości, droga hamowania, skanowanie, rejestrator, dokumentacja końcowa | planowane |