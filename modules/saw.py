"""Modul perhitungan Simple Additive Weighting (SAW) untuk kriteria benefit."""

from __future__ import annotations

import numpy as np


def saw_hitung(
    matriks: list[list[float]],
    bobot: list[float],
    kode_list: list[str],
    nama_list: list[str],
) -> list[dict]:
    """
    Menghitung skor dan ranking SAW (semua kriteria bersifat benefit):
      r_ij = x_ij / max(x_j)
      V_i  = Σ(w_j × r_ij)

    Mengembalikan list dict terurut descending berdasarkan v:
      {kode, nama, normalisasi (list), v, rank}
    """
    arr = np.asarray(matriks, dtype=float)
    w = np.asarray(bobot, dtype=float)
    w = w / np.sum(w)

    max_kolom = np.max(arr, axis=0)
    r_matriks = arr / max_kolom
    skor_v = r_matriks @ w

    hasil = []
    for i in range(len(kode_list)):
        hasil.append(
            {
                "kode": kode_list[i],
                "nama": nama_list[i],
                "normalisasi": r_matriks[i].tolist(),
                "v": float(skor_v[i]),
            }
        )

    hasil.sort(key=lambda item: item["v"], reverse=True)
    for idx, item in enumerate(hasil, start=1):
        item["rank"] = idx

    return hasil