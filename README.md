# SPK Pemilihan Dosen Terbaik — Universitas Nusantara Mandiri (UNM)

Aplikasi web **Sistem Pendukung Keputusan (SPK)** berbasis Streamlit untuk proyek UAS mata kuliah Sistem Pendukung Keputusan (Kelompok 5). Membandingkan 4 metode perangkingan: **SAW**, **WP**, **TOPSIS**, dan **AHP-TOPSIS** menggunakan bobot dari **AHP**.

## Konteks Proyek
- **Studi Kasus:** Universitas Nusantara Mandiri (fiktif) — Pendidikan Tinggi Swasta
- **Kriteria:** 6 kriteria (semua *Benefit*): Kinerja, Disiplin, Kehadiran, Kerja sama tim, Inovasi, Kepemimpinan
- **Alternatif:** 15 dosen (`A`–`O`), skala penilaian 1–100
- **Sumber Data:** Google Sheets (`Pembobotan AHP` dan `Data`) dengan fallback CSV lokal di folder `data/`

## Cara Menjalankan
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
streamlit run app.py