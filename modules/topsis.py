"""Modul perhitungan TOPSIS (Technique for Order Preference by Similarity to Ideal Solution)."""

from __future__ import annotations

import numpy as np


def topsis_hitung(
    matriks: list[list[float]],
    bobot: list[float],
    kode_list: list[str],
    nama_list: list[str],
) -> dict:
    """
    Menghitung TOPSIS (semua kriteria benefit -> A+ = max, A- = min):
      r_ij = x_ij / √(Σx_ij²)
      v_ij = w_j × r_ij
      D+   = √Σ(v_ij - A+j)²
      D-   = √Σ(v_ij - A-j)²
      V_i  = D- / (D+ + D-)
    """
    arr = np.asarray(matriks, dtype=float)
    w = np.asarray(bobot, dtype=float)
    w = w / np.sum(w)

    pembagi = np.sqrt(np.sum(arr ** 2, axis=0))
    normalisasi = arr / pembagi
    terbobot = normalisasi * w

    a_plus = np.max(terbobot, axis=0)
    a_min = np.min(terbobot, axis=0)

    d_plus = np.sqrt(np.sum((terbobot - a_plus) ** 2, axis=1))
    d_min = np.sqrt(np.sum((terbobot - a_min) ** 2, axis=1))

    denom = d_plus + d_min
    skor_v = np.where(denom > 0, d_min / denom, 0.0)

    hasil = []
    for i in range(len(kode_list)):
        hasil.append(
            {
                "kode": kode_list[i],
                "nama": nama_list[i],
                "d_plus": float(d_plus[i]),
                "d_min": float(d_min[i]),
                "v": float(skor_v[i]),
            }
        )

    hasil.sort(key=lambda item: item["v"], reverse=True)
    for idx, item in enumerate(hasil, start=1):
        item["rank"] = idx

    return {
        "hasil": hasil,
        "a_plus": a_plus.tolist(),
        "a_min": a_min.tolist(),
        "terbobot": terbobot.tolist(),
        "normalisasi": normalisasi.tolist(),
    }