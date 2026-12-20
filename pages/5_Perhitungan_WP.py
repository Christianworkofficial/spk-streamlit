"""Halaman 5 — Perhitungan Metode Weighted Product (WP)."""

import pandas as pd
import streamlit as st

from modules import utils, wp

st.set_page_config(page_title="Perhitungan WP — SPK UNM", page_icon="✖️", layout="wide")
utils.load_css()

st.title("✖️ 5. Perhitungan WP (Weighted Product)")
st.markdown(
    "Semua kriteria bersifat *benefit* (pangkat positif): "
    "$S_i = \\prod_{j=1}^{6} x_{ij}^{w_j}$ dan $V_i = \\frac{S_i}{\\sum S}$."
)

kode_alt = utils.load_kode_alternatif()
nama_alt = utils.load_nama_alternatif()
kode_krit = utils.load_kode_kriteria()
matriks_nilai = utils.load_matriks_nilai()
bobot_ahp = utils.load_bobot_list()

total_w = sum(bobot_ahp)
st.info(f"Verifikasi normalisasi bobot: Σw = {utils.format_angka(total_w, 4)} (semua pangkat positif).")

hasil = wp.wp_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)
top1 = hasil[0]

st.success(
    f"🏆 Peringkat 1 WP: **{top1['kode']} — {top1['nama']}** "
    f"dengan **S = {utils.format_angka(top1['s'], 4)}** dan **V = {utils.format_angka(top1['v'], 4)}**"
)

st.markdown("### 1. Nilai Pangkat Kriteria ($x_{ij}^{w_j}$)")
map_pangkat = {item["kode"]: item["pangkat"] for item in hasil}
rows_p = []
for k, nm in zip(kode_alt, nama_alt):
    row = {"Kode": k, "Nama Dosen": nm}
    for j, ck in enumerate(kode_krit):
        row[f"x^w ({ck})"] = utils.format_angka(map_pangkat[k][j], 4)
    rows_p.append(row)
st.dataframe(pd.DataFrame(rows_p), use_container_width=True, hide_index=True)

st.markdown("### 2. Vektor S, Vektor V, dan Ranking WP")
df_rank = pd.DataFrame(
    [
        {
            "Rank": item["rank"],
            "Kode": item["kode"],
            "Nama Dosen": item["nama"],
            "Vektor S": utils.format_angka(item["s"], 4),
            "Vektor V (WP)": utils.format_angka(item["v"], 4),
        }
        for item in hasil
    ]
)
st.dataframe(df_rank, use_container_width=True, hide_index=True)
st.caption(f"Total ΣV = {utils.format_angka(sum(item['v'] for item in hasil), 4)}")