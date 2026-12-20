"""Halaman 8 — Perbandingan Hasil 4 Metode, Korelasi Spearman, dan Uji Sensitivitas."""

import pandas as pd
import streamlit as st

from modules import ahp_topsis, perbandingan, saw, topsis, utils, wp

st.set_page_config(page_title="Perbandingan Hasil — SPK UNM", page_icon="📊", layout="wide")
utils.load_css()

st.title("📊 8. Perbandingan Hasil 4 Metode & Uji Sensitivitas")

kode_alt = utils.load_kode_alternatif()
nama_alt = utils.load_nama_alternatif()
kode_krit = utils.load_kode_kriteria()
nama_krit = utils.load_nama_kriteria()
matriks_nilai = utils.load_matriks_nilai()
bobot_ahp = utils.load_bobot_list()

hasil_saw = saw.saw_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)
hasil_wp = wp.wp_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)
hasil_topsis = topsis.topsis_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)["hasil"]
hasil_ahp_topsis = ahp_topsis.ahp_topsis_hitung(matriks_nilai, bobot_ahp, kode_alt, nama_alt)["hasil"]

# 1. Tabel Perbandingan Ranking 15 Dosen
st.markdown("### 1. Tabel Perbandingan Ranking 4 Metode (15 Dosen)")
tabel_comp = perbandingan.tabel_perbandingan(hasil_saw, hasil_wp, hasil_topsis, hasil_ahp_topsis)
df_comp = pd.DataFrame(
    [
        {
            "Kode": kode,
            "Nama Dosen": data["nama"],
            "SAW": data["saw"],
            "WP": data["wp"],
            "TOPSIS": data["topsis"],
            "AHP-TOPSIS": data["ahp_topsis"],
        }
        for kode, data in tabel_comp.items()
    ]
)
st.dataframe(df_comp, use_container_width=True, hide_index=True)

# 2. Grafik Perbandingan Ranking
st.markdown("### 2. Grafik Perbandingan Ranking Antar Metode")
chart_df = df_comp.set_index("Kode")[["SAW", "WP", "TOPSIS", "AHP-TOPSIS"]]
st.line_chart(chart_df)
st.caption("Catatan: Semakin kecil angka peringkat (mendekati 1), semakin baik posisi dosen.")

# 3. Korelasi Spearman
st.markdown("### 3. Korelasi Peringkat Spearman")
kor = perbandingan.korelasi_semua(hasil_saw, hasil_wp, hasil_topsis, hasil_ahp_topsis)
df_kor = pd.DataFrame(
    [
        {
            "Pasangan Metode": pasangan,
            "Korelasi Spearman (ρ)": utils.format_angka(nilai, 4),
            "Interpretasi": perbandingan.interpretasi_spearman(nilai),
        }
        for pasangan, nilai in kor.items()
    ]
)
st.dataframe(df_kor, use_container_width=True, hide_index=True)

# 4. Uji Sensitivitas
st.markdown("---")
st.markdown("### 4. Uji Sensitivitas Bobot (±20%)")
st.write("Simulasikan perubahan bobot salah satu kriteria sebesar +20% atau -20% (dinormalisasi ulang) untuk melihat stabilitas Top 3.")

opsi_krit = [f"{k} — {n} (bobot awal: {w:.3f})" for k, n, w in zip(kode_krit, nama_krit, bobot_ahp)]
col_s1, col_s2, col_s3 = st.columns([2, 1, 1])
with col_s1:
    pilihan_krit = st.selectbox("Pilih Kriteria yang Diuji", opsi_krit)
with col_s2:
    pilihan_delta = st.radio("Perubahan Bobot", ["+20%", "-20%"], horizontal=True)
with col_s3:
    st.write("")
    st.write("")
    jalankan_uji = st.button("Uji Sensitivitas", type="primary", use_container_width=True)

if jalankan_uji:
    idx_krit = opsi_krit.index(pilihan_krit)
    delta_val = 20.0 if pilihan_delta == "+20%" else -20.0
    hasil_sens = perbandingan.uji_sensitivitas(
        matriks_nilai, bobot_ahp, kode_alt, nama_alt, idx_krit, delta_val
    )

    st.markdown("#### Perbandingan Bobot (Sebelum vs Sesudah Normalisasi Ulang)")
    df_bobot_sens = pd.DataFrame(
        {
            "Kriteria": [f"{k} {n}" for k, n in zip(kode_krit, nama_krit)],
            "Bobot Awal": [utils.format_angka(w, 4) for w in bobot_ahp],
            f"Bobot Baru ({pilihan_delta} pada {kode_krit[idx_krit]})": [
                utils.format_angka(w, 4) for w in hasil_sens["bobot_baru"]
            ],
        }
    )
    st.dataframe(df_bobot_sens, use_container_width=True, hide_index=True)

    st.markdown("#### Top 3 Sebelum vs Sesudah Uji Sensitivitas")
    sebelum_map = {
        "SAW": hasil_saw[:3],
        "WP": hasil_wp[:3],
        "TOPSIS": hasil_topsis[:3],
        "AHP-TOPSIS": hasil_ahp_topsis[:3],
    }
    sesudah_map = {
        "SAW": hasil_sens["saw"][:3],
        "WP": hasil_sens["wp"][:3],
        "TOPSIS": hasil_sens["topsis"][:3],
        "AHP-TOPSIS": hasil_sens["ahp_topsis"][:3],
    }

    rows_top3 = []
    for metode in ["SAW", "WP", "TOPSIS", "AHP-TOPSIS"]:
        sbl = ", ".join(f"#{x['rank']} {x['kode']} ({x['nama'].split(',')[0]})" for x in sebelum_map[metode])
        ssd = ", ".join(f"#{x['rank']} {x['kode']} ({x['nama'].split(',')[0]})" for x in sesudah_map[metode])
        stabil = "Tetap" if [x["kode"] for x in sebelum_map[metode]] == [x["kode"] for x in sesudah_map[metode]] else "Berubah"
        rows_top3.append(
            {
                "Metode": metode,
                "Top 3 Sebelum": sbl,
                "Top 3 Sesudah": ssd,
                "Status Top 3": stabil,
            }
        )
    st.dataframe(pd.DataFrame(rows_top3), use_container_width=True, hide_index=True)

# 5. Jawaban 3 Pertanyaan Wajib Analisis
st.markdown("---")
st.markdown("### 5. Analisis 3 Pertanyaan Wajib")

with st.expander("a) Apakah hasil TOPSIS sama dengan SAW?", expanded=True):
    st.write(
        "Pada dataset UNM ini, urutan **Top 3 (G, E, C)** serta mayoritas posisi peringkat antara TOPSIS dan SAW "
        f"sangat selaras (korelasi Spearman ρ = **{utils.format_angka(kor['SAW vs TOPSIS'], 4)}**). "
        "Jika ada selisih tipis di peringkat tengah, penyebabnya adalah perbedaan mekanisme normalisasi dan agregasi: "
        "SAW memakai normalisasi linear terhadap nilai maksimum kolom lalu menjumlahkan terbobot, sedangkan TOPSIS memakai "
        "normalisasi vektor Euclidean dan mengukur jarak relatif terhadap solusi ideal positif (A⁺) dan negatif (A⁻)."
    )

with st.expander("b) Mengapa hasil WP bisa sedikit berbeda dengan SAW?", expanded=True):
    st.write(
        f"Korelasi Spearman SAW vs WP sangat tinggi (**ρ = {utils.format_angka(kor['SAW vs WP'], 4)}**), namun terjadi "
        "pergeseran kecil di peringkat tengah (misalnya pertukaran posisi Rank 9–10 antara **B — Budi Santoso** dan "
        "**O — Oktavia Rahma**). Penyebabnya, WP menggunakan agregasi **multiplikatif (perkalian berpangkat bobot)** "
        "sehingga nilai yang relatif lebih rendah pada kriteria berbobot besar (seperti C1 Kinerja dan C5 Inovasi) "
        "memberikan penalti lebih kuat dibanding penjumlahan linear pada SAW yang bersifat kompensatoris penuh."
    )

with st.expander("c) Metode mana yang paling stabil dan direkomendasikan?", expanded=True):
    st.write(
        "Seluruh metode menunjukkan konsistensi sangat tinggi (**ρ ≥ 0,98**), khususnya pada Top 3 (**G, E, C**) yang "
        "tidak berubah lintas metode maupun pada uji sensitivitas ±20%. Untuk implementasi operasional HR Analytics di UNM, "
        "**AHP-TOPSIS** paling direkomendasikan karena memadukan keunggulan pembobotan terstruktur yang teruji konsistensinya "
        "(AHP, CR ≤ 0,1) dengan evaluasi jarak dua arah terhadap profil ideal terbaik dan terburuk (TOPSIS)."
    )