"""Modul perhitungan Analytic Hierarchy Process (AHP): bobot, λmax, CI, dan CR."""

from __future__ import annotations

import numpy as np

RI_TABLE: dict[int, float] = {
    1: 0.00,
    2: 0.00,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}


def hitung_bobot(matriks: list[list[float]] | np.ndarray) -> list[float]:
    """
    Menghitung vektor bobot prioritas AHP menggunakan metode geometric mean per baris,
    kemudian dinormalisasi sehingga total bobot = 1.
    """
    arr = np.asarray(matriks, dtype=float)
    n = arr.shape[0]
    geo_mean = np.prod(arr, axis=1) ** (1.0 / n)
    bobot = geo_mean / np.sum(geo_mean)
    return bobot.tolist()


def lambda_max(matriks: list[list[float]] | np.ndarray, bobot: list[float]) -> float:
    """Menghitung λmax = rata-rata dari (A · w) / w (selaras dengan Google Sheets)."""
    arr = np.asarray(matriks, dtype=float)
    w = np.asarray(bobot, dtype=float)
    aw = arr @ w
    return float(np.mean(aw / w))


def ci(lmax: float, n: int) -> float:
    """Menghitung Consistency Index: CI = (λmax - n) / (n - 1)."""
    if n <= 1:
        return 0.0
    return float((lmax - n) / (n - 1))


def cr(ci_val: float, n: int) -> float:
    """Menghitung Consistency Ratio: CR = CI / RI[n]."""
    ri_val = RI_TABLE.get(n, 1.49)
    if ri_val == 0:
        return 0.0
    return float(ci_val / ri_val)


def status_cr(cr_val: float) -> str:
    """Mengembalikan status konsistensi matriks AHP berdasarkan ambang 0,1."""
    if cr_val <= 0.1:
        return "KONSISTEN (CR ≤ 0,1)"
    return "TIDAK KONSISTEN (CR > 0,1)"