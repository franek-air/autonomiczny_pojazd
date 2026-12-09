import math

import pytest

from autonomia.planowanie.trasa import dlugosc_trasy


def test_pusta_trasa_ma_dlugosc_zero():
    assert dlugosc_trasy([], 1.0) == 0.0


def test_trasa_jednej_komorki_ma_dlugosc_zero():
    assert dlugosc_trasy([(0, 0)], 1.0) == 0.0


def test_ruchy_proste_kosztuja_jedna_komorke():
    assert dlugosc_trasy([(0, 0), (1, 0), (2, 0)], 1.0) == 2.0


def test_ruch_skosny_kosztuje_pierwiastek_z_dwoch():
    assert dlugosc_trasy([(0, 0), (1, 1)], 1.0) == pytest.approx(math.sqrt(2))


def test_dlugosc_skaluje_sie_z_rozmiarem_komorki():
    assert dlugosc_trasy([(0, 0), (1, 0)], 0.5) == 0.5