"""Halaman 1 — Data Kriteria Penilaian."""

import streamlit as st

from modules import utils

st.set_page_config(page_title="Data Kriteria — SPK UNM", page_icon="📌", layout="wide")
utils.load_css()

st.title("📌 1. Data Kriteria Penilaian")
st.write(
    "Seluruh 6 kriteria penilaian dosen di Universitas Nusantara Mandiri bersifat **Benefit** "
    "(semakin tinggi nilai, semakin baik kinerja dosen)."
)

df_kriteria = utils.load_kriteria()

df_tampil = df_kriteria.rename(
    columns={
        "kode": "Kode",
        "nama_kriteria": "Nama Kriteria",
        "arti": "Arti di Konteks Universitas",
        "jenis": "Jenis",
        "bobot": "Bobot AHP",
    }
).copy()
df_tampil["Persentase (%)"] = (df_tampil["Bobot AHP"] * 100).map(lambda x: f"{x:.1f}%")
df_tampil["Bobot AHP"] = df_tampil["Bobot AHP"].map(lambda x: utils.format_angka(x, 4))

st.dataframe(df_tampil, use_container_width=True, hide_index=True)

total_bobot = float(df_kriteria["bobot"].sum())
if abs(total_bobot - 1.0) <= 1e-4:
    st.success(f"Total Bobot Kriteria = {utils.format_angka(total_bobot, 4)} (Valid: Σw = 1).")
else:
    st.warning(
        f"Total Bobot Kriteria = {utils.format_angka(total_bobot, 4)} (Perhatian: Σw ≠ 1, "
        "periksa kembali pembobotan AHP)."
    )

st.markdown("### Visualisasi Bobot Kriteria")
chart_df = df_kriteria.copy()
chart_df["Kriteria"] = chart_df["kode"] + " — " + chart_df["nama_kriteria"]
st.bar_chart(chart_df.set_index("Kriteria")["bobot"], color="#1F4E78")