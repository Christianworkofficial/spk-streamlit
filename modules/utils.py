"""Utilitas pemuatan data (Google Sheets + fallback CSV lokal), CSS, dan format angka."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests
import streamlit as st

# ==============================================================================
# KONFIGURASI SUMBER DATA
# ==============================================================================
USE_GOOGLE_SHEETS: bool = True
ID_GOOGLE_SHEETS: str = "1ABEDTJKojySV_KTgVO1TwDkvdOtDntWERjTqV-AgKwU"

# Nama tab aktual di Google Sheets "PROJEK SPK UAS Kelompok 5"
TAB_PEMBOBOTAN_AHP: str = "Pembobotan AHP"
TAB_DATA: str = "Data"

BASE_DIR: Path = Path(__file__).resolve().parent.parent
DATA_DIR: Path = BASE_DIR / "data"
ASSETS_DIR: Path = BASE_DIR / "assets"

KRITERIA_KODE: list[str] = ["C1", "C2", "C3", "C4", "C5", "C6"]


def _sheet_url(nama_tab: str) -> str:
    """Membentuk URL export CSV Google Sheets berdasarkan nama tab."""
    encoded_tab = quote(nama_tab, safe="")
    return (
        f"https://docs.google.com/spreadsheets/d/{ID_GOOGLE_SHEETS}"
        f"/gviz/tq?tqx=out:csv&sheet={encoded_tab}"
    )


def _to_float(val: str | float | int) -> float:
    """Konversi aman string angka (mendukung koma/titik desimal) ke float."""
    if isinstance(val, (int, float)):
        return float(val)
    cleaned = str(val).strip().replace(",", ".")
    return float(cleaned)


@st.cache_data(ttl=300, show_spinner=False)
def _fetch_sheet_rows(nama_tab: str) -> list[list[str]]:
    """Mengambil isi mentah tab Google Sheets sebagai list of rows (CSV)."""
    url = _sheet_url(nama_tab)
    resp = requests.get(url, timeout=12)
    resp.raise_for_status()
    text = resp.text.lstrip("\ufeff").strip()

    # Deteksi apabila Google Sheets belum dipublish dan mengembalikan HTML login
    if not text or text.startswith("<") or "<!DOCTYPE" in text[:200].upper():
        raise ValueError(
            f"Tab '{nama_tab}' mengembalikan HTML (kemungkinan belum Publish to web)."
        )

    reader = csv.reader(io.StringIO(text))
    return [row for row in reader if any(cell.strip() for cell in row)]


def _read_csv(nama_tab: str, filename: str) -> pd.DataFrame:
    """
    Pembaca CSV generik: mencoba Google Sheets jika USE_GOOGLE_SHEETS=True,
    lalu otomatis fallback ke folder data/ lokal jika gagal.
    """
    if USE_GOOGLE_SHEETS:
        try:
            url = _sheet_url(nama_tab)
            resp = requests.get(url, timeout=12)
            resp.raise_for_status()
            text = resp.text.lstrip("\ufeff").strip()
            if text.startswith("<") or "<!DOCTYPE" in text[:200].upper():
                raise ValueError("Respons Google Sheets berupa HTML.")
            return pd.read_csv(io.StringIO(text))
        except Exception:
            pass
    return pd.read_csv(DATA_DIR / filename)


def cek_sumber_data() -> tuple[str, bool]:
    """Memeriksa apakah aplikasi sedang menggunakan Google Sheets atau fallback lokal."""
    if not USE_GOOGLE_SHEETS:
        return "CSV Lokal (USE_GOOGLE_SHEETS = False)", False
    try:
        rows = _fetch_sheet_rows(TAB_DATA)
        if rows:
            return "Google Sheets (Live)", True
    except Exception:
        pass
    return "CSV Lokal (Fallback — Google Sheets tidak dapat diakses)", False


def load_kriteria() -> pd.DataFrame:
    """Memuat tabel 6 kriteria beserta arti, jenis, dan bobot AHP."""
    if USE_GOOGLE_SHEETS:
        try:
            rows = _fetch_sheet_rows(TAB_PEMBOBOTAN_AHP)
            records = []
            mulai = False
            for row in rows:
                c0 = row[0].strip() if len(row) > 0 else ""
                c1 = row[1].strip() if len(row) > 1 else ""
                if c0 == "Kode" and c1 == "Kriteria":
                    mulai = True
                    continue
                if mulai:
                    if c0 in KRITERIA_KODE and len(row) >= 5:
                        records.append(
                            {
                                "kode": c0,
                                "nama_kriteria": row[1].strip(),
                                "arti": row[2].strip(),
                                "jenis": row[3].strip(),
                                "bobot": _to_float(row[4]),
                            }
                        )
                    elif records:
                        break
            if len(records) == 6:
                return pd.DataFrame(records)
        except Exception:
            pass

    df = pd.read_csv(DATA_DIR / "kriteria.csv")
    df["bobot"] = df["bobot"].astype(float)
    return df


def _parse_tab_data() -> pd.DataFrame | None:
    """Mem-parsing tabel 15 dosen (A-O) dari tab 'Data' di Google Sheets."""
    rows = _fetch_sheet_rows(TAB_DATA)
    records = []
    mulai = False
    for row in rows:
        c0 = row[0].strip() if len(row) > 0 else ""
        c1 = row[1].strip() if len(row) > 1 else ""
        if c0 == "Kode" and "Nama" in c1:
            mulai = True
            continue
        if mulai:
            if len(c0) == 1 and c0.isalpha() and len(row) >= 8:
                records.append(
                    {
                        "kode": c0,
                        "nama_dosen": c1,
                        "C1": _to_float(row[2]),
                        "C2": _to_float(row[3]),
                        "C3": _to_float(row[4]),
                        "C4": _to_float(row[5]),
                        "C5": _to_float(row[6]),
                        "C6": _to_float(row[7]),
                    }
                )
            elif records:
                break
    return pd.DataFrame(records) if len(records) >= 1 else None


def load_alternatif() -> pd.DataFrame:
    """Memuat tabel 15 alternatif dosen (kode dan nama_dosen)."""
    if USE_GOOGLE_SHEETS:
        try:
            df = _parse_tab_data()
            if df is not None and not df.empty:
                return df[["kode", "nama_dosen"]].reset_index(drop=True)
        except Exception:
            pass

    return pd.read_csv(DATA_DIR / "alternatif.csv")[["kode", "nama_dosen"]]


def load_nilai() -> pd.DataFrame:
    """Memuat tabel nilai 15 dosen x 6 kriteria (kode, C1..C6)."""
    if USE_GOOGLE_SHEETS:
        try:
            df = _parse_tab_data()
            if df is not None and not df.empty:
                return df[["kode"] + KRITERIA_KODE].reset_index(drop=True)
        except Exception:
            pass

    df = pd.read_csv(DATA_DIR / "nilai.csv")
    for col in KRITERIA_KODE:
        df[col] = df[col].astype(float)
    return df[["kode"] + KRITERIA_KODE]


def load_matriks_ahp() -> pd.DataFrame:
    """Memuat matriks perbandingan berpasangan AHP 6x6 (index & kolom: C1..C6)."""
    if USE_GOOGLE_SHEETS:
        try:
            rows = _fetch_sheet_rows(TAB_PEMBOBOTAN_AHP)
            matriks_dict: dict[str, list[float]] = {}
            di_bagian_matriks = False
            for row in rows:
                joined = " ".join(cell.strip() for cell in row)
                if "MATRIKS PERBANDINGAN AHP" in joined.upper():
                    di_bagian_matriks = True
                    continue
                if di_bagian_matriks:
                    c0 = row[0].strip() if len(row) > 0 else ""
                    if c0 in KRITERIA_KODE and len(row) >= 7:
                        matriks_dict[c0] = [_to_float(row[j]) for j in range(1, 7)]
                    elif len(matriks_dict) == 6:
                        break
            if len(matriks_dict) == 6:
                data = [matriks_dict[k] for k in KRITERIA_KODE]
                return pd.DataFrame(data, index=KRITERIA_KODE, columns=KRITERIA_KODE)
        except Exception:
            pass

    df = pd.read_csv(DATA_DIR / "matriks_ahp.csv", index_col=0)
    df = df.loc[KRITERIA_KODE, KRITERIA_KODE].astype(float)
    return df


def load_bobot_ahp() -> pd.DataFrame:
    """Memuat tabel bobot AHP final (kode, nama_kriteria, bobot)."""
    if USE_GOOGLE_SHEETS:
        try:
            df_krit = load_kriteria()
            if len(df_krit) == 6:
                return df_krit[["kode", "nama_kriteria", "bobot"]].reset_index(drop=True)
        except Exception:
            pass

    df = pd.read_csv(DATA_DIR / "bobot_ahp.csv")
    df["bobot"] = df["bobot"].astype(float)
    return df[["kode", "nama_kriteria", "bobot"]]


# ==============================================================================
# HELPER LIST & MATRIKS
# ==============================================================================
def load_kode_alternatif() -> list[str]:
    """Mengembalikan daftar kode 15 dosen (A-O)."""
    return load_alternatif()["kode"].tolist()


def load_nama_alternatif() -> list[str]:
    """Mengembalikan daftar nama lengkap 15 dosen."""
    return load_alternatif()["nama_dosen"].tolist()


def load_kode_kriteria() -> list[str]:
    """Mengembalikan daftar kode 6 kriteria (C1-C6)."""
    return load_kriteria()["kode"].tolist()


def load_nama_kriteria() -> list[str]:
    """Mengembalikan daftar nama 6 kriteria."""
    return load_kriteria()["nama_kriteria"].tolist()


def load_matriks_nilai() -> list[list[float]]:
    """Mengembalikan matriks nilai 15x6 sebagai list bersarang float."""
    df_nilai = load_nilai()
    return df_nilai[KRITERIA_KODE].astype(float).values.tolist()


def load_bobot_list() -> list[float]:
    """Mengembalikan daftar 6 bobot AHP final sebagai list float."""
    return load_bobot_ahp()["bobot"].astype(float).tolist()


def format_angka(x: float, n: int = 4) -> str:
    """Memformat bilangan float dengan n angka di belakang koma."""
    return f"{float(x):.{n}f}"


def load_css() -> None:
    """Memuat file assets/style.css ke halaman Streamlit."""
    css_path = ASSETS_DIR / "style.css"
    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)