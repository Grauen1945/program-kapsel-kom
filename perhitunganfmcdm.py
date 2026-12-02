import numpy as np
import pandas as pd
from parser import fmt_tfn_plain


def mu_F(A: np.ndarray, B: np.ndarray) -> float:
    """Persamaan (4.53): mu_F(A, B) = (a1 + 2*a2 + a3 - b1 - 2*b2 - b3) / 2"""
    return float((A[0] + 2 * A[1] + A[2] - B[0] - 2 * B[1] - B[2]) / 2.0)


def P_func(A: np.ndarray, B: np.ndarray) -> float:
    """Persamaan (4.52): P(A, B) = mu_F(A, B) jika >= 0, selainnya 0"""
    val = mu_F(A, B)
    return val if val >= 0 else 0.0


def _hitung_langkah_2_3(D: np.ndarray, kriteria_info: list, alternatif_names: list):
    m, n, _ = D.shape
    S_mat = np.zeros((m, n))
    I_mat = np.zeros((m, n))
    logs = []

    for j in range(n):
        nama_k, tipe_k, _ = kriteria_info[j]
        is_benefit = "Benefit" in tipe_k
        rincian_krit = []

        for i in range(m):
            A_ij = D[i, j]
            s_pairs, i_pairs = [], []
            s_total, i_total = 0.0, 0.0

            for k in range(m):
                if k == i:
                    continue
                A_kj = D[k, j]

                if is_benefit:
                    pair_s = (A_ij, A_kj, f"P(A_{{{i+1},{j+1}}}, A_{{{k+1},{j+1}}})")
                    pair_i = (A_kj, A_ij, f"P(A_{{{k+1},{j+1}}}, A_{{{i+1},{j+1}}})")
                else:
                    pair_s = (A_kj, A_ij, f"P(A_{{{k+1},{j+1}}}, A_{{{i+1},{j+1}}})")
                    pair_i = (A_ij, A_kj, f"P(A_{{{i+1},{j+1}}}, A_{{{k+1},{j+1}}})")

                mu_s, p_s = mu_F(pair_s[0], pair_s[1]), P_func(pair_s[0], pair_s[1])
                s_total += p_s
                s_pairs.append({"sym": pair_s[2], "num_A": pair_s[0], "num_B": pair_s[1], "mu": mu_s, "p": p_s})

                mu_i, p_i = mu_F(pair_i[0], pair_i[1]), P_func(pair_i[0], pair_i[1])
                i_total += p_i
                i_pairs.append({"sym": pair_i[2], "num_A": pair_i[0], "num_B": pair_i[1], "mu": mu_i, "p": p_i})

            S_mat[i, j] = s_total
            I_mat[i, j] = i_total
            rincian_krit.append({
                "i": i,
                "alt": alternatif_names[i],
                "A_ij": A_ij,
                "s_pairs": s_pairs,
                "s_total": s_total,
                "i_pairs": i_pairs,
                "i_total": i_total,
            })

        logs.append({
            "j": j,
            "kriteria": nama_k,
            "tipe": tipe_k,
            "is_benefit": is_benefit,
            "detail": rincian_krit,
        })

    return S_mat, I_mat, logs


def _hitung_langkah_6_7(S_tilde: np.ndarray, I_tilde: np.ndarray, alternatif_names: list, mode: str):
    """Menghitung Indeks Kekuatan (mode='S') atau Indeks Kelemahan (mode='I')."""
    m = len(alternatif_names)
    hasil = np.zeros(m)
    logs = []

    for i in range(m):
        pairs_detail, vals = [], []

        for k in range(m):
            if k != i:
                A, B = (S_tilde[i], S_tilde[k]) if mode == "S" else (S_tilde[k], S_tilde[i])
                sym = (
                    f"P(\\tilde{{S}}_{{{i+1}}}, \\tilde{{S}}_{{{k+1}}})"
                    if mode == "S"
                    else f"P(\\tilde{{S}}_{{{k+1}}}, \\tilde{{S}}_{{{i+1}}})"
                )
                mu_v, p_v = mu_F(A, B), P_func(A, B)
                pairs_detail.append({"sym": sym, "A": A, "B": B, "mu": mu_v, "p": p_v})
                vals.append(p_v)

        for k in range(m):
            if k != i:
                A, B = (I_tilde[k], I_tilde[i]) if mode == "S" else (I_tilde[i], I_tilde[k])
                sym = (
                    f"P(\\tilde{{I}}_{{{k+1}}}, \\tilde{{I}}_{{{i+1}}})"
                    if mode == "S"
                    else f"P(\\tilde{{I}}_{{{i+1}}}, \\tilde{{I}}_{{{k+1}}})"
                )
                mu_v, p_v = mu_F(A, B), P_func(A, B)
                pairs_detail.append({"sym": sym, "A": A, "B": B, "mu": mu_v, "p": p_v})
                vals.append(p_v)

        hasil[i] = sum(vals)
        key_val = "S_i" if mode == "S" else "I_i"
        logs.append({
            "i": i,
            "alt": alternatif_names[i],
            "pairs": pairs_detail,
            "vals": vals,
            key_val: hasil[i],
        })

    return hasil, logs


def jalankan_fmcdm(D: np.ndarray, W: np.ndarray, kriteria_info: list, alternatif_names: list) -> dict:
    """Menjalankan seluruh tahapan FMCDM dan mengembalikan dictionary hasil lengkap."""
    m, n, _ = D.shape

    # Langkah 2 & 3
    S_mat, I_mat, log_langkah2_3 = _hitung_langkah_2_3(D, kriteria_info, alternatif_names)

    # Langkah 4 & 5
    S_tilde_mat = np.zeros((m, n, 3))
    I_tilde_mat = np.zeros((m, n, 3))
    S_tilde = np.zeros((m, 3))
    I_tilde = np.zeros((m, 3))

    for i in range(m):
        for j in range(n):
            S_tilde_mat[i, j] = S_mat[i, j] * W[j]
            I_tilde_mat[i, j] = I_mat[i, j] * W[j]
            S_tilde[i] += S_tilde_mat[i, j]
            I_tilde[i] += I_tilde_mat[i, j]

    # Langkah 6 & 7
    S_i, log_langkah6 = _hitung_langkah_6_7(S_tilde, I_tilde, alternatif_names, mode="S")
    I_i, log_langkah7 = _hitung_langkah_6_7(S_tilde, I_tilde, alternatif_names, mode="I")

    # Langkah 8 & 9
    t_i = np.array([(S_i[i] / (S_i[i] + I_i[i])) if (S_i[i] + I_i[i]) > 0 else 0.0 for i in range(m)])

    hasil_rows = [
        {
            "Alternatif": alternatif_names[i],
            "Indeks Kekuatan Terbobot (S̃_i)": fmt_tfn_plain(S_tilde[i], 4),
            "Indeks Kelemahan Terbobot (Ĩ_i)": fmt_tfn_plain(I_tilde[i], 4),
            "Indeks Kekuatan (S_i)": round(float(S_i[i]), 4),
            "Indeks Kelemahan (I_i)": round(float(I_i[i]), 4),
            "Indeks Kinerja (t_i)": round(float(t_i[i]), 4),
        }
        for i in range(m)
    ]

    df_rank = (
        pd.DataFrame(hasil_rows)
        .sort_values(by="Indeks Kinerja (t_i)", ascending=False)
        .reset_index(drop=True)
    )
    df_rank.index = df_rank.index + 1
    df_rank.index.name = "Rank"

    return {
        "D": D,
        "W": W,
        "alternatif_names": alternatif_names,
        "S_mat": S_mat,
        "I_mat": I_mat,
        "log_langkah2_3": log_langkah2_3,
        "S_tilde_mat": S_tilde_mat,
        "I_tilde_mat": I_tilde_mat,
        "S_tilde": S_tilde,
        "I_tilde": I_tilde,
        "S_i": S_i,
        "log_langkah6": log_langkah6,
        "I_i": I_i,
        "log_langkah7": log_langkah7,
        "t_i": t_i,
        "df_rank": df_rank,
    }