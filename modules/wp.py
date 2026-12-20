"""Modul perhitungan Weighted Product (WP) untuk kriteria benefit."""

from __future__ import annotations

import numpy as np


def wp_hitung(
    matriks: list[list[float]],
    bobot: list[float],
    kode_list: list[str],
    nama_list: list[str],
) -> list[dict]:
    """
    Menghitung skor dan ranking WP (semua kriteria benefit -> pangkat positif):
      S_i = Π(x_ij ^ w_j)
      V_i = S_i / ΣS

    Mengembalikan list dict terurut descending berdasarkan v:
      {kode, nama, pangkat (list), s, v, rank}
    """
    arr = np.asarray(matriks, dtype=float)
    w = np.asarray(bobot, dtype=float)
    w = w / np.sum(w)

    pangkat = np.power(arr, w)
    vektor_s = np.prod(pangkat, axis=1)
    total_s = float(np.sum(vektor_s))
    vektor_v = vektor_s / total_s

    hasil = []
    for i in range(len(kode_list)):
        hasil.append(
            {
                "kode": kode_list[i],
                "nama": nama_list[i],
                "pangkat": pangkat[i].tolist(),
                "s": float(vektor_s[i]),
                "v": float(vektor_v[i]),
            }
        )

    hasil.sort(key=lambda item: item["v"], reverse=True)
    for idx, item in enumerate(hasil, start=1):
        item["rank"] = idx

    return hasil