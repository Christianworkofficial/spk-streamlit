"""Halaman 3 — Pembobotan Kriteria dengan Analytic Hierarchy Process (AHP)."""

import numpy as np
import pandas as pd
import streamlit as st

from modules import ahp, utils

st.set_page_config(page_title="Pembobotan AHP — SPK UNM", page_icon="⚖️", layout="wide")
utils.load_css()

st.title("⚖️ 3. Pembobotan Kriteria (AHP)")
st.write(
    "Ubah nilai perbandingan berpasangan pada **15 sel segitiga atas** (skala Saaty 0,1–9). "
    "Nilai diagonal otomatis `1` dan segitiga bawah otomatis kebalikannya (`1/x`)."
)

kode_krit = utils.load_kode_kriteria()
nama_krit = utils.load_nama_kriteria()
df_matriks_awal = utils.load_matriks_ahp()
n = len(kode_krit)

st.markdown("### Input Matriks Perbandingan Berpasangan (6×6)")

with st.form("form_ahp"):
    matriks_input = np.ones((n, n), dtype=float)

    # Header kolom
    header_cols = st.columns(n + 1)
    header_cols[0].markdown("**Kriteria**")
    for j in range(n):
        header_cols[j + 1].markdown(f"**{kode_krit[j]}**")

    for i in range(n):
        row_cols = st.columns(n + 1)
        row_cols[0].markdown(f"**{kode_krit[i]}** ({nama_krit[i]})")
        for j in range(n):
            if i == j:
                matriks_input[i, j] = 1.0
                row_cols[j + 1].markdown("`1.000`")
            elif j > i:
                default_val = float(df_matriks_awal.iloc[i, j])
                val = row_cols[j + 1].number_input(
                    label=f"{kode_krit[i]} vs {kode_krit[j]}",
                    min_value=0.1,
                    max_value=9.0,
                    value=round(default_val, 3),
                    step=0.01,
                    format="%.3f",
                    label_visibility="collapsed",
                    key=f"ahp_{i}_{j}",
                )
                matriks_input[i, j] = val
                matriks_input[j, i] = 1.0 / val
            else:
                # Ditampilkan setelah segitiga atas terisi; placeholder rapi di form
                val_bawah = 1.0 / float(df_matriks_awal.iloc[j, i])
                row_cols[j + 1].caption(f"auto (≈ {val_bawah:.3f})")

    submitted = st.form_submit_button("Hitung AHP", type="primary")

# Sinkronkan segitiga bawah dari nilai input aktual
for i in range(n):
    for j in range(i + 1, n):
        matriks_input[j, i] = 1.0 / matriks_input[i, j]

st.markdown("### Matriks Perbandingan Lengkap (Resiprokal Otomatis)")
df_matriks_full = pd.DataFrame(matriks_input, index=kode_krit, columns=kode_krit)
st.dataframe(df_matriks_full.map(lambda x: utils.format_angka(x, 4)), use_container_width=True)

# Hitung bobot dan konsistensi (selalu tampil untuk matriks saat ini / hasil klik Hitung AHP)
bobot = ahp.hitung_bobot(matriks_input)
lmax = ahp.lambda_max(matriks_input, bobot)
ci_val = ahp.ci(lmax, n)
ri_val = ahp.RI_TABLE[n]
cr_val = ahp.cr(ci_val, n)
status = ahp.status_cr(cr_val)

if submitted:
    st.toast("Perhitungan AHP diperbarui.", icon="✅")

st.markdown("### Hasil Pembobotan & Uji Konsistensi AHP")

col_tbl, col_uji = st.columns([1.3, 1])

with col_tbl:
    df_bobot = pd.DataFrame(
        {
            "Kode": kode_krit,
            "Nama Kriteria": nama_krit,
            "Bobot Prioritas": [utils.format_angka(w, 4) for w in bobot],
            "Persentase": [f"{w * 100:.2f}%" for w in bobot],
        }
    )
    st.dataframe(df_bobot, use_container_width=True, hide_index=True)

with col_uji:
    df_konsistensi = pd.DataFrame(
        {
            "Parameter": ["Jumlah Kriteria (n)", "λmax", "CI", "RI (n = 6)", "CR", "Status"],
            "Nilai": [
                str(n),
                utils.format_angka(lmax, 4),
                utils.format_angka(ci_val, 4),
                utils.format_angka(ri_val, 2),
                utils.format_angka(cr_val, 4),
                status,
            ],
        }
    )
    st.dataframe(df_konsistensi, use_container_width=True, hide_index=True)

if cr_val <= 0.1:
    st.success(f"Matriks perbandingan {status} — CR = {utils.format_angka(cr_val, 4)}. Bobot layak digunakan.")
else:
    st.error(
        f"Matriks perbandingan {status} — CR = {utils.format_angka(cr_val, 4)}. "
        "Revisi nilai perbandingan berpasangan agar CR ≤ 0,1."
    )