"""Punkt wejścia używany przy budowaniu paczki przez PyInstaller."""
from autonomia.cli import main

if __name__ == "__main__":
    raise SystemExit(main())