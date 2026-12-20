"""Modul perbandingan 4 metode SPK: korelasi Spearman dan uji sensitivitas bobot."""

from __future__ import annotations

from modules.ahp_topsis import ahp_topsis_hitung
from modules.saw import saw_hitung
from modules.topsis import topsis_hitung
from modules.wp import wp_hitung


def spearman(rank_a: list[int | float], rank_b: list[int | float]) -> float:
    """Menghitung koefisien korelasi peringkat Spearman: 1 - (6·Σd²) / (n·(n² - 1))."""
    n = len(rank_a)
    if n <= 1:
        return 1.0
    sum_d2 = sum((float(a) - float(b)) ** 2 for a, b in zip(rank_a, rank_b))
    return float(1.0 - (6.0 * sum_d2) / (n * (n ** 2 - 1)))


def interpretasi_spearman(rho: float) -> str:
    """Memberikan interpretasi kekuatan konsistensi korelasi Spearman."""
    if rho >= 0.9:
        return "Sangat konsisten (ρ ≥ 0,90)"
    if rho >= 0.7:
        return "Konsisten (0,70 ≤ ρ < 0,90)"
    return "Cukup berbeda (ρ < 0,70)"


def tabel_perbandingan(
    hasil_saw: list[dict],
    hasil_wp: list[dict],
    hasil_topsis: list[dict],
    hasil_ahp_topsis: list[dict],
) -> dict[str, dict]:
    """
    Menggabungkan ranking 4 metode ke dalam dict berindeks kode dosen:
      {kode: {nama, saw, wp, topsis, ahp_topsis}}
    """
    map_saw = {item["kode"]: item for item in hasil_saw}
    map_wp = {item["kode"]: item["rank"] for item in hasil_wp}
    map_topsis = {item["kode"]: item["rank"] for item in hasil_topsis}
    map_ahp_topsis = {item["kode"]: item["rank"] for item in hasil_ahp_topsis}

    kode_terurut = sorted(map_saw.keys())
    tabel: dict[str, dict] = {}
    for kode in kode_terurut:
        tabel[kode] = {
            "nama": map_saw[kode]["nama"],
            "saw": map_saw[kode]["rank"],
            "wp": map_wp[kode],
            "topsis": map_topsis[kode],
            "ahp_topsis": map_ahp_topsis[kode],
        }
    return tabel


def korelasi_semua(
    hasil_saw: list[dict],
    hasil_wp: list[dict],
    hasil_topsis: list[dict],
    hasil_ahp_topsis: list[dict],
) -> dict[str, float]:
    """Menghitung korelasi Spearman untuk seluruh 6 pasangan metode."""
    tabel = tabel_perbandingan(hasil_saw, hasil_wp, hasil_topsis, hasil_ahp_topsis)
    kodes = list(tabel.keys())

    r_saw = [tabel[k]["saw"] for k in kodes]
    r_wp = [tabel[k]["wp"] for k in kodes]
    r_topsis = [tabel[k]["topsis"] for k in kodes]
    r_ahp_topsis = [tabel[k]["ahp_topsis"] for k in kodes]

    return {
        "SAW vs WP": spearman(r_saw, r_wp),
        "SAW vs TOPSIS": spearman(r_saw, r_topsis),
        "SAW vs AHP-TOPSIS": spearman(r_saw, r_ahp_topsis),
        "WP vs TOPSIS": spearman(r_wp, r_topsis),
        "WP vs AHP-TOPSIS": spearman(r_wp, r_ahp_topsis),
        "TOPSIS vs AHP-TOPSIS": spearman(r_topsis, r_ahp_topsis),
    }


def uji_sensitivitas(
    matriks: list[list[float]],
    bobot_asli: list[float],
    kode_list: list[str],
    nama_list: list[str],
    idx_krit: int,
    delta_persen: float,
) -> dict:
    """
    Mengubah bobot kriteria ke-idx_krit sebesar ±delta_persen%,
    menormalisasi ulang agar total bobot = 1, lalu menghitung ulang 4 metode.
    """
    bobot_mod = list(bobot_asli)
    bobot_mod[idx_krit] = max(0.0001, bobot_mod[idx_krit] * (1.0 + delta_persen / 100.0))
    total = sum(bobot_mod)
    bobot_baru = [w / total for w in bobot_mod]

    hasil_saw = saw_hitung(matriks, bobot_baru, kode_list, nama_list)
    hasil_wp = wp_hitung(matriks, bobot_baru, kode_list, nama_list)
    hasil_topsis = topsis_hitung(matriks, bobot_baru, kode_list, nama_list)["hasil"]
    hasil_ahp_topsis = ahp_topsis_hitung(matriks, bobot_baru, kode_list, nama_list)["hasil"]

    return {
        "bobot_baru": bobot_baru,
        "saw": hasil_saw,
        "wp": hasil_wp,
        "topsis": hasil_topsis,
        "ahp_topsis": hasil_ahp_topsis,
    }