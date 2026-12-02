import json
import os
import streamlit as st

SAVE_FILE = "fmcdm_data.json"
PREFIXES = ("alt_", "krit_nama_", "krit_tipe_", "krit_bobot_", "cell_")


def load_saved_data() -> dict:
    """Memuat data terakhir dari file JSON lokal jika tersedia."""
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_current_data() -> None:
    """Menyimpan seluruh input saat ini ke file JSON lokal."""
    data = {
        "jml_alt": st.session_state.get("jml_alt", 3),
        "jml_krit": st.session_state.get("jml_krit", 3),
        "inputs": {
            k: v for k, v in st.session_state.items() if k.startswith(PREFIXES)
        },
    }
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def init_session_state() -> None:
    """Menginisialisasi session_state dari file tersimpan saat pertama kali dibuka."""
    if "initialized" not in st.session_state:
        saved = load_saved_data()
        st.session_state["jml_alt"] = saved.get("jml_alt", 3)
        st.session_state["jml_krit"] = saved.get("jml_krit", 3)
        for k, v in saved.get("inputs", {}).items():
            st.session_state[k] = v
        st.session_state["initialized"] = True


def reset_semua_data() -> None:
    """Menghapus file penyimpanan dan mengembalikan seluruh input ke kondisi awal."""
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)
    for k in list(st.session_state.keys()):
        if k.startswith(PREFIXES):
            del st.session_state[k]
    st.session_state["jml_alt"] = 3
    st.session_state["jml_krit"] = 3