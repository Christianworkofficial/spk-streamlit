"""Halaman 4 — Perhitungan Metode Simple Additive Weighting (SAW)."""

import pandas as pd
import streamlit as st

from modules import saw, utils

st.set_page_config(page_title="Perhitungan SAW — SPK UNM", page_icon="➕", layout="wide")
utils.load_css()

st.title("➕ 4. Perhitungan SAW (Simple Additive Weighting)")
st.markdown(
    "Rumus kriteria *benefit*: $r_{ij} = \\frac{x_{ij}}{\\max(x_j)}$ dan nilai preferensi "
    "$V_i = \\sum_{j=1}^{6} (w_j \\cdot r_{ij})$."
)

kode_alt = utils.load_kode_alternatif()
nama_alt = utils.load_nama_alternatif()
kode_krit = utils.load_kode_kriteria()
matriks_nilai = utils.load_matriks_nilai()
bobot_ahp = utils.load_bobot_list()

hasil = saw.saw_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)
top1 = hasil[0]

st.success(
    f"🏆 Peringkat 1 SAW: **{top1['kode']} — {top1['nama']}** "
    f"dengan nilai preferensi **V = {utils.format_angka(top1['v'], 4)}**"
)

st.markdown("### 1. Matriks Keputusan (X)")
df_x = pd.DataFrame(matriks_nilai, columns=kode_krit)
df_x.insert(0, "Nama Dosen", nama_alt)
df_x.insert(0, "Kode", kode_alt)
st.dataframe(df_x, use_container_width=True, hide_index=True)

st.markdown("### 2. Matriks Normalisasi (R)")
map_norm = {item["kode"]: item["normalisasi"] for item in hasil}
rows_r = []
for k, nm in zip(kode_alt, nama_alt):
    row = {"Kode": k, "Nama Dosen": nm}
    for j, ck in enumerate(kode_krit):
        row[f"r_{ck}"] = utils.format_angka(map_norm[k][j], 4)
    rows_r.append(row)
st.dataframe(pd.DataFrame(rows_r), use_container_width=True, hide_index=True)

st.markdown("### 3. Nilai Preferensi (V) dan Ranking SAW")
df_rank = pd.DataFrame(
    [
        {
            "Rank": item["rank"],
            "Kode": item["kode"],
            "Nama Dosen": item["nama"],
            "Nilai V (SAW)": utils.format_angka(item["v"], 4),
        }
        for item in hasil
    ]
)
st.dataframe(df_rank, use_container_width=True, hide_index=True)