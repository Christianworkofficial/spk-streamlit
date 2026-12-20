"""Dashboard Utama — SPK Pemilihan Dosen Terbaik Universitas Nusantara Mandiri (UNM)."""

import pandas as pd
import streamlit as st

from modules import ahp, saw, topsis, utils

st.set_page_config(
    page_title="SPK Pemilihan Dosen Terbaik — UNM",
    page_icon="🎓",
    layout="wide",
)

utils.load_css()

# Muat data dari single source of truth
df_kriteria = utils.load_kriteria()
kode_alt = utils.load_kode_alternatif()
nama_alt = utils.load_nama_alternatif()
matriks_nilai = utils.load_matriks_nilai()
matriks_ahp_df = utils.load_matriks_ahp()
bobot_ahp = utils.load_bobot_list()

# Hitung konsistensi AHP, SAW, dan TOPSIS
bobot_calc = ahp.hitung_bobot(matriks_ahp_df.values)
lmax_val = ahp.lambda_max(matriks_ahp_df.values, bobot_calc)
ci_val = ahp.ci(lmax_val, len(bobot_calc))
cr_val = ahp.cr(ci_val, len(bobot_calc))

hasil_saw = saw.saw_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)
hasil_topsis = topsis.topsis_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)["hasil"]

# Status sumber data di sidebar
status_teks, is_live = utils.cek_sumber_data()
with st.sidebar:
    st.markdown("### Status Sumber Data")
    if is_live:
        st.success(status_teks)
    else:
        st.warning(status_teks)
    st.caption("Proyek UAS SPK — Kelompok 5 (UNM Fiktif)")

# Header Dashboard
st.title("🎓 SPK Pemilihan Dosen Terbaik")
st.subheader("Universitas Nusantara Mandiri (UNM) — Comparative DSS: SAW, WP, TOPSIS, AHP-TOPSIS")
st.markdown("---")

# 4 Kartu Statistik
idx_max_bobot = int(df_kriteria["bobot"].idxmax())
krit_tertinggi = df_kriteria.loc[idx_max_bobot]

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Jumlah Dosen", f"{len(kode_alt)} Alternatif", "Kode A–O")
with col2:
    st.metric("Jumlah Kriteria", f"{len(df_kriteria)} Kriteria", "Semua Benefit")
with col3:
    st.metric(
        "Bobot Tertinggi",
        f"{krit_tertinggi['bobot'] * 100:.1f}%",
        f"{krit_tertinggi['kode']} — {krit_tertinggi['nama_kriteria']}",
    )
with col4:
    st.metric("CR AHP", utils.format_angka(cr_val, 4), ahp.status_cr(cr_val))

st.markdown("### 🏆 Top 3 Dosen Terbaik (Berdasarkan Metode SAW)")
top3 = hasil_saw[:3]
medali = ["🥇 Peringkat 1 — Rekomendasi Utama", "🥈 Peringkat 2 — Shortlist", "🥉 Peringkat 3 — Shortlist"]
cols_top = st.columns(3)
for col, item, label in zip(cols_top, top3, medali):
    with col:
        st.markdown(
            f"""
            <div class="top3-card">
                <div class="rank-badge">{label}</div>
                <div class="dosen-name">{item['kode']} — {item['nama']}</div>
                <div class="dosen-score">Nilai Preferensi SAW: <strong>{utils.format_angka(item['v'], 4)}</strong></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("---")

# Grafik Bobot Kriteria & Tabel Ringkas SAW vs TOPSIS
col_kiri, col_kanan = st.columns([1, 1.2])

with col_kiri:
    st.markdown("### 📊 Distribusi Bobot Kriteria (AHP)")
    chart_df = df_kriteria.copy()
    chart_df["Label"] = chart_df["kode"] + " " + chart_df["nama_kriteria"]
    st.bar_chart(chart_df.set_index("Label")["bobot"], color="#1F4E78")

with col_kanan:
    st.markdown("### 📋 Ringkasan Perbandingan Ranking: SAW vs TOPSIS")
    map_topsis = {item["kode"]: item for item in hasil_topsis}
    rows_comp = []
    for item in hasil_saw:
        t_item = map_topsis[item["kode"]]
        rows_comp.append(
            {
                "Kode": item["kode"],
                "Nama Dosen": item["nama"],
                "V (SAW)": utils.format_angka(item["v"], 4),
                "Rank SAW": item["rank"],
                "V (TOPSIS)": utils.format_angka(t_item["v"], 4),
                "Rank TOPSIS": t_item["rank"],
                "Selisih Rank": abs(item["rank"] - t_item["rank"]),
            }
        )
    st.dataframe(pd.DataFrame(rows_comp), use_container_width=True, hide_index=True)

st.markdown("---")
st.caption(
    "Dashboard HR Analytics — SPK Pemilihan Dosen Terbaik Universitas Nusantara Mandiri (Studi Kasus Fiktif) | "
    "Kelompok 5 Mata Kuliah Sistem Pendukung Keputusan."
)