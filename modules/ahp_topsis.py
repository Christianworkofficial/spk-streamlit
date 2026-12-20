"""Modul perhitungan AHP-TOPSIS (TOPSIS dengan bobot kriteria dari AHP)."""

from __future__ import annotations

from modules.topsis import topsis_hitung


def ahp_topsis_hitung(
    matriks: list[list[float]],
    bobot_ahp: list[float],
    kode_list: list[str],
    nama_list: list[str],
) -> dict:
    """Menjalankan TOPSIS menggunakan vektor bobot prioritas dari AHP."""
    return topsis_hitung(matriks, bobot_ahp, kode_list, nama_list)


def catatan_identik() -> str:
    """Catatan metodologis mengapa hasil TOPSIS dan AHP-TOPSIS identik."""
    return (
        "AHP-TOPSIS = TOPSIS dengan bobot dari AHP. Jika TOPSIS di halaman sebelumnya "
        "memakai bobot AHP yang sama, maka hasil ranking akan identik. Ini bukan kesalahan."
    )