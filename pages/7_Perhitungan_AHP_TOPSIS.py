"""Halaman 7 — Perhitungan Metode Hybrid AHP-TOPSIS."""

import pandas as pd
import streamlit as st

from modules import ahp, ahp_topsis, utils

st.set_page_config(page_title="Perhitungan AHP-TOPSIS — SPK UNM", page_icon="🔗", layout="wide")
utils.load_css()

st.title("🔗 7. Perhitungan Hybrid AHP-TOPSIS")
st.info(ahp_topsis.catatan_identik())

kode_alt = utils.load_kode_alternatif()
nama_alt = utils.load_nama_alternatif()
kode_krit = utils.load_kode_kriteria()
matriks_nilai = utils.load_matriks_nilai()
bobot_ahp = utils.load_bobot_list()
matriks_ahp_df = utils.load_matriks_ahp()

# Cek konsistensi bobot AHP sebelum menjalankan TOPSIS
bobot_calc = ahp.hitung_bobot(matriks_ahp_df.values)
lmax = ahp.lambda_max(matriks_ahp_df.values, bobot_calc)
cr_val = ahp.cr(ahp.ci(lmax, len(bobot_calc)), len(bobot_calc))
st.caption(
    f"Validasi Bobot AHP: CR = {utils.format_angka(cr_val, 4)} ({ahp.status_cr(cr_val)}) | "
    "Semua kriteria benefit → A⁺ = max, A⁻ = min."
)

res = ahp_topsis.ahp_topsis_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)
hasil = res["hasil"]
top1 = hasil[0]

st.success(
    f"🏆 Peringkat 1 AHP-TOPSIS: **{top1['kode']} — {top1['nama']}** "
    f"dengan **V = {utils.format_angka(top1['v'], 4)}**"
)

st.markdown("### 1. Matriks Normalisasi Vektor ($r_{ij}$)")
df_norm = pd.DataFrame(
    [[utils.format_angka(val, 4) for val in row] for row in res["normalisasi"]],
    columns=kode_krit,
)
df_norm.insert(0, "Nama Dosen", nama_alt)
df_norm.insert(0, "Kode", kode_alt)
st.dataframe(df_norm, use_container_width=True, hide_index=True)

st.markdown("### 2. Matriks Terbobot AHP ($v_{ij} = w_{AHP,j} \\cdot r_{ij}$)")
df_terbobot = pd.DataFrame(
    [[utils.format_angka(val, 4) for val in row] for row in res["terbobot"]],
    columns=kode_krit,
)
df_terbobot.insert(0, "Nama Dosen", nama_alt)
df_terbobot.insert(0, "Kode", kode_alt)
st.dataframe(df_terbobot, use_container_width=True, hide_index=True)

st.markdown("### 3. Solusi Ideal Positif (A⁺) dan Negatif (A⁻)")
df_ideal = pd.DataFrame(
    [
        {"Solusi Ideal": "A⁺ (Max)", **{ck: utils.format_angka(v, 4) for ck, v in zip(kode_krit, res["a_plus"])}},
        {"Solusi Ideal": "A⁻ (Min)", **{ck: utils.format_angka(v, 4) for ck, v in zip(kode_krit, res["a_min"])}},
    ]
)
st.dataframe(df_ideal, use_container_width=True, hide_index=True)

st.markdown("### 4. Jarak D⁺, D⁻, Nilai Preferensi (V), dan Ranking AHP-TOPSIS")
df_rank = pd.DataFrame(
    [
        {
            "Rank": item["rank"],
            "Kode": item["kode"],
            "Nama Dosen": item["nama"],
            "D⁺": utils.format_angka(item["d_plus"], 4),
            "D⁻": utils.format_angka(item["d_min"], 4),
            "Nilai V (AHP-TOPSIS)": utils.format_angka(item["v"], 4),
        }
        for item in hasil
    ]
)
st.dataframe(df_rank, use_container_width=True, hide_index=True)