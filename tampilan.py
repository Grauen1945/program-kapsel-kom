import streamlit as st
from storage import save_current_data, reset_semua_data
from parser import fmt_tfn


def render_sidebar() -> tuple[int, int]:
    with st.sidebar:
        st.header("Pengaturan Dimensi")
        st.number_input("Jumlah Alternatif m (1-10)", 1, 10, key="jml_alt", on_change=save_current_data)
        st.number_input("Jumlah Kriteria n (1-10)", 1, 10, key="jml_krit", on_change=save_current_data)
        st.divider()
        st.button("Reset / Hapus Data Tersimpan", use_container_width=True, on_click=reset_semua_data)
        st.caption("Status: Auto-save aktif (tersimpan di fmcdm_data.json)")
    return st.session_state["jml_alt"], st.session_state["jml_krit"]


def render_input_kriteria(n: int) -> list:
    st.subheader("1. Definisi Kriteria & Vektor Bobot Fuzzy ($W_j$)")
    krit_cols = st.columns(min(n, 5))
    kriteria_info = []

    for j in range(n):
        with krit_cols[j % 5]:
            with st.container(border=True):
                st.session_state.setdefault(f"krit_nama_{j}", f"C{j+1}")
                st.session_state.setdefault(f"krit_tipe_{j}", "Benefit (J)")
                st.session_state.setdefault(f"krit_bobot_{j}", "0.5 0.75 1.0")

                nama_k = st.text_input(f"Kriteria C{j+1}", key=f"krit_nama_{j}", on_change=save_current_data)
                tipe_k = st.selectbox(
                    f"Atribut ({nama_k})",
                    options=["Benefit (J)", "Cost (J')"],
                    key=f"krit_tipe_{j}",
                    on_change=save_current_data,
                )
                bobot_str = st.text_input(f"Bobot W{j+1}", key=f"krit_bobot_{j}", on_change=save_current_data)
                kriteria_info.append((nama_k or f"C{j+1}", tipe_k, bobot_str))
    return kriteria_info


def render_input_matriks(m: int, n: int, kriteria_info: list) -> tuple[list, list]:
    st.subheader("2. Matriks Keputusan Fuzzy $D = (A_{ij})$")
    header_cols = st.columns([2] + [1.5] * n)
    header_cols[0].markdown("**Alternatif ($X_i$)**")
    for j, (nama_k, tipe_k, _) in enumerate(kriteria_info):
        header_cols[j + 1].markdown(f"**{nama_k}** *[{tipe_k}]*")

    alternatif_names, raw_matrix = [], []
    for i in range(m):
        row_cols = st.columns([2] + [1.5] * n)
        st.session_state.setdefault(f"alt_{i}", f"X{i+1}")
        alt_name = row_cols[0].text_input(
            f"Alt {i+1}", key=f"alt_{i}", label_visibility="collapsed", on_change=save_current_data
        )
        alternatif_names.append(alt_name or f"X{i+1}")

        row_vals = []
        for j in range(n):
            st.session_state.setdefault(f"cell_{i}_{j}", "0.5 0.75 1.0")
            val_str = row_cols[j + 1].text_input(
                f"A_{i}_{j}", key=f"cell_{i}_{j}", label_visibility="collapsed", on_change=save_current_data
            )
            row_vals.append(val_str)
        raw_matrix.append(row_vals)

    save_current_data()
    return alternatif_names, raw_matrix


def render_hasil_tabs(res: dict) -> None:
    D, W = res["D"], res["W"]
    m, n, _ = D.shape
    alternatif_names = res["alternatif_names"]
    S_mat, I_mat = res["S_mat"], res["I_mat"]
    S_tilde_mat, I_tilde_mat = res["S_tilde_mat"], res["I_tilde_mat"]
    S_tilde, I_tilde = res["S_tilde"], res["I_tilde"]
    S_i, I_i, t_i = res["S_i"], res["I_i"], res["t_i"]
    df_rank = res["df_rank"]

    st.success(
        f"Alternatif Terbaik: **{df_rank.iloc[0]['Alternatif']}** "
        f"dengan Indeks Kinerja Total $t_i$ = **{df_rank.iloc[0]['Indeks Kinerja (t_i)']}**"
    )

    tabs = st.tabs([
        "Hasil Ranking & Ringkasan",
        "1. Matriks $D$ & Bobot $W$",
        "2-3. Matriks $S_{ij}$ & $I_{ij}$",
        "4-5. Terbobot Fuzzy ($\\tilde{S}_i, \\tilde{I}_i$)",
        "6. Indeks Kekuatan ($S_i$)",
        "7. Indeks Kelemahan ($I_i$)",
        "8-9. Kinerja Total ($t_i$)",
    ])

    # Tab 0: Ringkasan
    with tabs[0]:
        st.markdown("### Peringkat Akhir Alternatif (Langkah 9)")
        st.dataframe(df_rank, use_container_width=True)
        st.divider()
        st.markdown("### Ringkasan Matriks Terbobot Fuzzy & Vektor Indeks Akhir")

        s_mat_tex = [" & ".join([fmt_tfn(S_tilde_mat[i, j], 4) for j in range(n)]) for i in range(m)]
        i_mat_tex = [" & ".join([fmt_tfn(I_tilde_mat[i, j], 4) for j in range(n)]) for i in range(m)]
        st.latex(
            r"\tilde{S}_{\text{mat}} = \begin{bmatrix} " + r" \\ ".join(s_mat_tex) + r" \end{bmatrix}, \qquad "
            r"\tilde{I}_{\text{mat}} = \begin{bmatrix} " + r" \\ ".join(i_mat_tex) + r" \end{bmatrix}"
        )

        s_vec_tex = [fmt_tfn(S_tilde[i], 4) for i in range(m)]
        i_vec_tex = [fmt_tfn(I_tilde[i], 4) for i in range(m)]
        st.latex(
            r"\tilde{S} = \begin{bmatrix} " + r" \\ ".join(s_vec_tex) + r" \end{bmatrix}, \qquad "
            r"\tilde{I} = \begin{bmatrix} " + r" \\ ".join(i_vec_tex) + r" \end{bmatrix}"
        )

        st.latex(
            r"S = \begin{bmatrix} " + r" \\ ".join([f"{v:.4f}" for v in S_i]) + r" \end{bmatrix}, \qquad "
            r"I = \begin{bmatrix} " + r" \\ ".join([f"{v:.4f}" for v in I_i]) + r" \end{bmatrix}, \qquad "
            r"t = \begin{bmatrix} " + r" \\ ".join([f"{v:.4f}" for v in t_i]) + r" \end{bmatrix}"
        )

    # Tab 1: Matriks D & W
    with tabs[1]:
        st.markdown("### Langkah 1: Matriks Keputusan $D = (A_{ij})$ dan Vektor Bobot $W = (W_j)$")
        rows_tex = [" & ".join([fmt_tfn(D[i, j], 2) for j in range(n)]) for i in range(m)]
        st.latex(r"D = \begin{bmatrix} " + r" \\ ".join(rows_tex) + r" \end{bmatrix}")
        st.latex(", \\quad ".join([f"W_{{{j+1}}} = {fmt_tfn(W[j], 2)}" for j in range(n)]))

    # Tab 2: Langkah 2 & 3
    with tabs[2]:
        st.markdown("### Langkah 2 & 3: Matriks Kekuatan ($S_{ij}$) & Kelemahan ($I_{ij}$)")
        st.latex(
            r"\mu_F(A, B) = \frac{a_1 + 2a_2 + a_3 - b_1 - 2b_2 - b_3}{2}, \qquad "
            r"P(A, B) = \max(0, \mu_F(A, B))"
        )
        s_rows = [" & ".join([f"{S_mat[i, j]:.4f}" for j in range(n)]) for i in range(m)]
        i_rows = [" & ".join([f"{I_mat[i, j]:.4f}" for j in range(n)]) for i in range(m)]
        st.latex(
            r"S = \begin{bmatrix} " + r" \\ ".join(s_rows) + r" \end{bmatrix}, \qquad "
            r"I = \begin{bmatrix} " + r" \\ ".join(i_rows) + r" \end{bmatrix}"
        )

        for blok in res["log_langkah2_3"]:
            j_idx = blok["j"] + 1
            with st.expander(f"Kriteria C{j_idx}: {blok['kriteria']} — {blok['tipe']}", expanded=False):
                for item in blok["detail"]:
                    i_idx = item["i"] + 1
                    st.markdown(f"**Alternatif $X_{{{i_idx}}}$ ({item['alt']})** — $A_{{{i_idx},{j_idx}}} = {fmt_tfn(item['A_ij'], 2)}$")
                    c1, c2 = st.columns(2)
                    with c1:
                        st.latex(_format_pair_equations(item["s_pairs"], f"S_{{{i_idx},{j_idx}}}", item["s_total"], dec=2))
                    with c2:
                        st.latex(_format_pair_equations(item["i_pairs"], f"I_{{{i_idx},{j_idx}}}", item["i_total"], dec=2))
                    st.divider()

    # Tab 3: Langkah 4 & 5
    with tabs[3]:
        st.markdown("### Langkah 4 & 5: Matriks & Vektor Kekuatan & Kelemahan Terbobot Fuzzy")
        st.latex(r"\tilde{S}_{ij} = S_{ij} W_j, \quad \tilde{I}_{ij} = I_{ij} W_j, \qquad \tilde{S}_i = \sum_{j=1}^{n} S_{ij} W_j, \quad \tilde{I}_i = \sum_{j=1}^{n} I_{ij} W_j")
        for i in range(m):
            i_idx = i + 1
            with st.expander(f"Equation Alternatif X{i_idx} ({alternatif_names[i]})", expanded=True):
                s_terms = " + ".join([rf"({S_mat[i, j]:.4f}){fmt_tfn(W[j], 2)}" for j in range(n)])
                s_prod = " + ".join([rf"{fmt_tfn(S_tilde_mat[i, j], 4)}" for j in range(n)])
                i_terms = " + ".join([rf"({I_mat[i, j]:.4f}){fmt_tfn(W[j], 2)}" for j in range(n)])
                i_prod = " + ".join([rf"{fmt_tfn(I_tilde_mat[i, j], 4)}" for j in range(n)])
                st.latex(
                    rf"\begin{{aligned}} "
                    rf"\tilde{{S}}_{{{i_idx}}} &= {s_terms} = {s_prod} = \mathbf{{{fmt_tfn(S_tilde[i], 4)}}} \\[6pt] "
                    rf"\tilde{{I}}_{{{i_idx}}} &= {i_terms} = {i_prod} = \mathbf{{{fmt_tfn(I_tilde[i], 4)}}} "
                    rf"\end{{aligned}}"
                )

    # Tab 4 & 5: Langkah 6 & 7
    with tabs[4]:
        st.markdown("### Langkah 6: Perhitungan Indeks Kekuatan ($S_i$)")
        st.latex(r"S_i = \sum_{k \neq i} P(\tilde{S}_i, \tilde{S}_k) + \sum_{k \neq i} P(\tilde{I}_k, \tilde{I}_i)")
        for item in res["log_langkah6"]:
            i_idx = item["i"] + 1
            with st.expander(f"Indeks Kekuatan X{i_idx} ({item['alt']}) — S_{i_idx} = {item['S_i']:.4f}", expanded=True):
                st.latex(_format_si_ii_equations(item, f"S_{{{i_idx}}}", item["S_i"]))

    with tabs[5]:
        st.markdown("### Langkah 7: Perhitungan Indeks Kelemahan ($I_i$)")
        st.latex(r"I_i = \sum_{k \neq i} P(\tilde{S}_k, \tilde{S}_i) + \sum_{k \neq i} P(\tilde{I}_i, \tilde{I}_k)")
        for item in res["log_langkah7"]:
            i_idx = item["i"] + 1
            with st.expander(f"Indeks Kelemahan X{i_idx} ({item['alt']}) — I_{i_idx} = {item['I_i']:.4f}", expanded=True):
                st.latex(_format_si_ii_equations(item, f"I_{{{i_idx}}}", item["I_i"]))

    # Tab 6: Langkah 8 & 9
    with tabs[6]:
        st.markdown("### Langkah 8 & 9: Agregasi Indeks Kinerja Total ($t_i$)")
        st.latex(r"t_i = \frac{S_i}{S_i + I_i}, \qquad 1 \le i \le m")
        t_lines = [
            rf"t_{{{i+1}}} \text{{ ({alternatif_names[i]})}} &= \frac{{{S_i[i]:.4f}}}{{{S_i[i]:.4f} + {I_i[i]:.4f}}} = \frac{{{S_i[i]:.4f}}}{{{S_i[i] + I_i[i]:.4f}}} = \mathbf{{{t_i[i]:.4f}}}"
            for i in range(m)
        ]
        st.latex(r"\begin{aligned} " + r" \\[8pt] ".join(t_lines) + r" \end{aligned}")
        st.divider()
        st.dataframe(df_rank, use_container_width=True)


def _format_pair_equations(pairs: list, target_sym: str, total: float, dec: int = 2) -> str:
    lines = []
    for p in pairs:
        A, B = p["num_A"], p["num_B"]
        lines.append(
            rf"{p['sym']} &= \max\left(0, \frac{{{A[0]:.{dec}f} + 2({A[1]:.{dec}f}) + {A[2]:.{dec}f} - {B[0]:.{dec}f} - 2({B[1]:.{dec}f}) - {B[2]:.{dec}f}}}{{2}}\right) = \max(0, {p['mu']:.4f}) = {p['p']:.4f}"
        )
    terms = " + ".join([f"{p['p']:.4f}" for p in pairs]) if pairs else "0"
    lines.append(rf"{target_sym} &= {terms} = \mathbf{{{total:.4f}}}")
    return r"\begin{aligned} " + r" \\ ".join(lines) + r" \end{aligned}"


def _format_si_ii_equations(item: dict, target_sym: str, total: float) -> str:
    lines = []
    for p in item["pairs"]:
        A, B = p["A"], p["B"]
        lines.append(
            rf"{p['sym']} &= \max\left(0, \frac{{{A[0]:.4f} + 2({A[1]:.4f}) + {A[2]:.4f} - {B[0]:.4f} - 2({B[1]:.4f}) - {B[2]:.4f}}}{{2}}\right) = \max(0, {p['mu']:.4f}) = {p['p']:.4f}"
        )
    sym_sum = " + ".join([p["sym"] for p in item["pairs"]]) if item["pairs"] else "0"
    val_sum = " + ".join([f"{v:.4f}" for v in item["vals"]]) if item["vals"] else "0"
    lines.append(rf"{target_sym} &= {sym_sum} = {val_sum} = \mathbf{{{total:.4f}}}")
    return r"\begin{aligned} " + r" \\ ".join(lines) + r" \end{aligned}"