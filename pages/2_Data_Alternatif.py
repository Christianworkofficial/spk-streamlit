"""Halaman 2 — Data Alternatif dan Nilai Penilaian 15 Dosen."""

import pandas as pd
import streamlit as st

from modules import utils

st.set_page_config(page_title="Data Alternatif — SPK UNM", page_icon="👩‍🏫", layout="wide")
utils.load_css()

st.title("👩‍🏫 2. Data Alternatif & Matriks Nilai (15 Dosen)")
st.write("Dataset penilaian 15 dosen kandidat (`A`–`O`) pada 6 kriteria dengan skala 1–100.")

df_alt = utils.load_alternatif()
df_nilai = utils.load_nilai()
kode_krit = utils.load_kode_kriteria()
nama_krit = utils.load_nama_kriteria()

df_gabung = pd.merge(df_alt, df_nilai, on="kode", how="inner")

rename_map = {"kode": "Kode", "nama_dosen": "Nama Dosen"}
for k, n in zip(kode_krit, nama_krit):
    rename_map[k] = f"{k} {n}"

df_tampil = df_gabung.rename(columns=rename_map)
st.dataframe(df_tampil, use_container_width=True, hide_index=True)

st.markdown("### Ringkasan Statistik per Kriteria")
kolom_nilai = [f"{k} {n}" for k, n in zip(kode_krit, nama_krit)]
ringkasan = pd.DataFrame(
    {
        "Minimum": df_tampil[kolom_nilai].min(),
        "Rata-rata": df_tampil[kolom_nilai].mean().round(2),
        "Maksimum": df_tampil[kolom_nilai].max(),
    }
)
st.dataframe(ringkasan, use_container_width=True)