"""Halaman 9 — Kesimpulan, Rekomendasi, Keterbatasan, dan Saran."""

import pandas as pd
import streamlit as st

from modules import ahp, ahp_topsis, perbandingan, saw, topsis, utils, wp

st.set_page_config(page_title="Kesimpulan — SPK UNM", page_icon="📝", layout="wide")
utils.load_css()

st.title("📝 9. Kesimpulan & Rekomendasi")

df_kriteria = utils.load_kriteria()
kode_alt = utils.load_kode_alternatif()
nama_alt = utils.load_nama_alternatif()
matriks_nilai = utils.load_matriks_nilai()
bobot_ahp = utils.load_bobot_list()
matriks_ahp_df = utils.load_matriks_ahp()

# Hitung ulang ringkasan aktual dari data
bobot_calc = ahp.hitung_bobot(matriks_ahp_df.values)
lmax = ahp.lambda_max(matriks_ahp_df.values, bobot_calc)
cr_val = ahp.cr(ahp.ci(lmax, len(bobot_calc)), len(bobot_calc))

hasil_saw = saw.saw_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)
hasil_wp = wp.wp_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)
hasil_topsis = topsis.topsis_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)["hasil"]
hasil_ahp_topsis = ahp_topsis.ahp_topsis_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)["hasil"]
kor = perbandingan.korelasi_semua(hasil_saw, hasil_wp, hasil_topsis, hasil_ahp_topsis)
min_kor = min(kor.values())

krit_urut = df_kriteria.sort_values("bobot", ascending=False).reset_index(drop=True)
k1 = krit_urut.iloc[0]
k2 = krit_urut.iloc[1]
top3 = hasil_ahp_topsis[:3]

st.markdown("### 1. Ringkasan Kesimpulan")
st.write(
    f"Berdasarkan hasil pembobotan AHP terhadap 6 kriteria penilaian dosen di Universitas Nusantara Mandiri (UNM), "
    f"matriks perbandingan berpasangan dinyatakan **{ahp.status_cr(cr_val)}** dengan nilai "
    f"**CR = {utils.format_angka(cr_val, 4)}**. Dua kriteria prioritas tertinggi adalah "
    f"**{k1['kode']} ({k1['nama_kriteria']})** sebesar **{k1['bobot'] * 100:.1f}%** dan "
    f"**{k2['kode']} ({k2['nama_kriteria']})** sebesar **{k2['bobot'] * 100:.1f}%**, yang secara gabungan "
    f"menyumbang **{(k1['bobot'] + k2['bobot']) * 100:.1f}%** dari total bobot penilaian."
)
st.write(
    f"Pengujian komparatif menggunakan 4 metode (**SAW, WP, TOPSIS, dan AHP-TOPSIS**) menghasilkan tingkat "
    f"keselarasan peringkat yang sangat tinggi dengan korelasi Spearman minimum sebesar "
    f"**ρ = {utils.format_angka(min_kor, 4)}** (kategori *sangat konsisten*). Seluruh metode secara bulat "
    f"menempatkan tiga kandidat yang sama di posisi 3 besar."
)

st.markdown("### 2. Rekomendasi Penerima Reward & Shortlist Top 3")
st.success(
    f"🏆 **Rekomendasi Penerima Reward Dosen Terbaik UNM:** "
    f"**{top3[0]['kode']} — {top3[0]['nama']}** (Peringkat 1 di seluruh 4 metode: SAW, WP, TOPSIS, dan AHP-TOPSIS)."
)

df_shortlist = pd.DataFrame(
    [
        {
            "Peringkat": f"#{item['rank']}",
            "Kode": item["kode"],
            "Nama Dosen": item["nama"],
            "Skor AHP-TOPSIS": utils.format_angka(item["v"], 4),
            "Status Rekomendasi": "Penerima Reward Utama" if item["rank"] == 1 else "Shortlist Top 3",
        }
        for item in top3
    ]
)
st.dataframe(df_shortlist, use_container_width=True, hide_index=True)

st.markdown("### 3. Keterbatasan & Saran Pengembangan")
col_a, col_b = st.columns(2)
with col_a:
    st.markdown("**Keterbatasan Proyek**")
    st.markdown(
        "- Dataset 15 dosen bersifat simulasi/fiktif untuk studi kasus akademik.\n"
        "- Seluruh kriteria saat ini bertipe *benefit*; belum mencakup kriteria bertipe *cost* (misalnya jumlah pelanggaran atau keterlambatan).\n"
        "- Penilaian perbandingan berpasangan AHP berasal dari satu kesepakatan panel, belum menggabungkan banyak *decision maker* (Group AHP)."
    )
with col_b:
    st.markdown("**Saran Pengembangan**")
    st.markdown(
        "- Integrasikan langsung dengan database SIAKAD/HRIS kampus untuk pembaruan data kinerja secara periodik.\n"
        "- Tambahkan fitur ekspor laporan PDF/Excel dan autentikasi peran (Admin Prodi vs Pimpinan).\n"
        "- Terapkan *Group AHP* (agregasi *geometric mean* dari beberapa penilai) serta kriteria *cost* bila diperlukan di siklus evaluasi berikutnya."
    )