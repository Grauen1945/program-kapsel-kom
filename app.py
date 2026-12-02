import streamlit as st
import numpy as np

from storage import init_session_state, save_current_data
from parser import parse_tfn
from fmcdm_engine import jalankan_fmcdm
from ui_components import (
    render_sidebar,
    render_input_kriteria,
    render_input_matriks,
    render_hasil_tabs,
)

# 1. Konfigurasi halaman & inisialisasi state penyimpanan
st.set_page_config(page_title="FMCDM - Equation View (Lee, 2003)", layout="wide")
init_session_state()

# 2. Header aplikasi
st.title("FMCDM: Indeks Kekuatan & Kelemahan")
st.markdown(
    "Kalkulator FMCDM\n\n"
    "Masukkan **3 angka TFN** (contoh: `0.5 0.75 1.0`) atau **1 angka tunggal** (contoh: `80`)."
)

# 3. Render komponen input (Sidebar, Kriteria, & Matriks Keputusan)
m, n = render_sidebar()
kriteria_info = render_input_kriteria(n)
alternatif_names, raw_matrix = render_input_matriks(m, n, kriteria_info)

st.divider()

# 4. Validasi input, eksekusi perhitungan, & tampilkan hasil
if st.button("Hitung & Tampilkan Equation Perhitungan", type="primary", use_container_width=True):
    save_current_data()
    errors = []
    W = np.zeros((n, 3))
    D = np.zeros((m, n, 3))

    # Parsing bobot kriteria W
    for j, (nama_k, _, bobot_str) in enumerate(kriteria_info):
        parsed, err = parse_tfn(bobot_str)
        if err:
            errors.append(f"Bobot **'{nama_k}'**: {err}")
        else:
            W[j] = parsed

    # Parsing matriks keputusan D
    for i in range(m):
        for j, (nama_k, _, _) in enumerate(kriteria_info):
            parsed, err = parse_tfn(raw_matrix[i][j])
            if err:
                errors.append(f"Matriks D pada **'{alternatif_names[i]}'** - **'{nama_k}'**: {err}")
            else:
                D[i, j] = parsed

    # Tampilkan error atau jalankan engine FMCDM
    if errors:
        for e in errors:
            st.error(e)
    else:
        hasil = jalankan_fmcdm(D, W, kriteria_info, alternatif_names)
        render_hasil_tabs(hasil)