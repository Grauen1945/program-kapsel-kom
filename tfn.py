import numpy as np

def parse_tfn(val_str: str, wajib_positif: bool = False):
    """Mengonversi input 1 angka (crisp) atau 3 angka TFN (a1, a2, a3) menjadi array numpy."""
    if val_str is None:
        return None, "Kosong"
    parts = str(val_str).strip().replace(",", " ").split()
    try:
        nums = [float(x) for x in parts]
        if len(nums) == 1:
            v = nums[0]
            if wajib_positif and v <= 0:
                return None, "Harus > 0"
            if v < 0:
                return None, "Tidak boleh negatif"
            return np.array([v, v, v], dtype=float), None
        elif len(nums) == 3:
            a1, a2, a3 = nums
            if wajib_positif and (a1 <= 0 or a2 <= 0 or a3 <= 0):
                return None, "Semua nilai harus > 0"
            if a1 < 0 or a2 < 0 or a3 < 0:
                return None, "Tidak boleh negatif"
            if not (a1 <= a2 <= a3):
                return None, "Urutan TFN harus a1 <= a2 <= a3"
            return np.array([a1, a2, a3], dtype=float), None
        else:
            return None, "Masukkan 1 angka atau 3 angka (a1 a2 a3)"
    except ValueError:
        return None, "Format bukan angka"


def fmt_tfn(arr: np.ndarray, dec: int = 4) -> str:
    """Format TFN untuk persamaan LaTeX."""
    return f"({arr[0]:.{dec}f},\\; {arr[1]:.{dec}f},\\; {arr[2]:.{dec}f})"


def fmt_tfn_plain(arr: np.ndarray, dec: int = 4) -> str:
    """Format TFN untuk tabel DataFrame."""
    return f"({arr[0]:.{dec}f}, {arr[1]:.{dec}f}, {arr[2]:.{dec}f})"