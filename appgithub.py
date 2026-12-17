import io
import math
import sqlite3
import pandas as pd
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN
# ==============================================================================
st.set_page_config(
    page_title="SPK Supplier Cafe — SAW Research Lab",
        layout="wide",
    initial_sidebar_state="expanded",
)

DB_FILE = "spk_saw_cafe.db"

# ==============================================================================
# CUSTOM CSS (TEMA CAFE: ESPRESSO SIDEBAR, ROASTED HERO, CARAMEL ACCENT)
# ==============================================================================
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Latar belakang utama */
.stApp {
    background-color: #F8F6F3;
    color: #231B16;
}

/* Area konten utama lebih lega */
.main .block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1200px;
}

/* Sembunyikan footer & toolbar berlebih bawaan Streamlit */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header[data-testid="stHeader"] {
    background: transparent;
}

/* Sidebar biru tua gelap */
section[data-testid="stSidebar"] {
    background-color: #1F1916 !important;
    border-right: 1px solid #332924;
}

section[data-testid="stSidebar"] > div:first-child {
    background-color: #1F1916 !important;
    padding-top: 1.4rem;
}

section[data-testid="stSidebar"] * {
    color: #D6CCC2;
}

/* Brand Sidebar */
.sidebar-brand {
    padding: 0 0.4rem 1.25rem 0.4rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    margin-bottom: 1rem;
}
.sidebar-brand-title {
    font-size: 1.5rem;
    font-weight: 800;
    letter-spacing: 0.04em;
    color: #FFFFFF !important;
    line-height: 1.1;
}
.sidebar-brand-accent {
    color: #D99B52 !important;
}
.sidebar-brand-sub {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #A89F96 !important;
    margin-top: 0.4rem;
}

/* Gaya radio navigation di sidebar agar seperti menu web modern */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 0.25rem;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background: transparent;
    border-radius: 10px;
    padding: 0.65rem 0.85rem;
    margin: 0 !important;
    cursor: pointer;
    transition: all 0.15s ease;
    border: 1px solid transparent;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: rgba(255, 255, 255, 0.07);
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"],
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    background: #362B25 !important;
    border-color: rgba(217, 155, 82, 0.35) !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child,
section[data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child,
section[data-testid="stSidebar"] div[role="radiogroup"] input[type="radio"] {
    display: none !important;
    width: 0 !important;
    height: 0 !important;
    margin: 0 !important;
}
section[data-testid="stSidebar"] label[data-baseweb="radio"] > div:last-child {
    padding-left: 0 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    width: 100% !important;
    display: flex !important;
    align-items: center !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label p {
    font-size: 0.92rem !important;
    font-weight: 500 !important;
    color: #D6CCC2 !important;
    margin: 0 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

/* Footer status di sidebar */
.sidebar-status {
    margin-top: 1.5rem;
    padding: 0.75rem 0.85rem;
    border-radius: 10px;
    font-size: 0.8rem;
    font-weight: 500;
    line-height: 1.4;
}
.sidebar-status-ok {
    background: rgba(217, 155, 82, 0.18);
    border: 1px solid rgba(217, 155, 82, 0.40);
    color: #F6DCBA !important;
}
.sidebar-status-warn {
    background: rgba(217, 119, 6, 0.22);
    border: 1px solid rgba(251, 191, 36, 0.4);
    color: #FDE68A !important;
}
.sidebar-version {
    margin-top: 1.4rem;
    padding-top: 0.9rem;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    font-size: 0.76rem;
    color: #8C8178 !important;
    text-align: center;
}

/* Judul Halaman */
.page-title {
    font-size: 1.55rem;
    font-weight: 700;
    color: #231B16;
    margin-bottom: 1rem;
    letter-spacing: -0.02em;
}

/* Hero Banner Teal */
.hero-banner {
    background: linear-gradient(120deg, #4A2C2A 0%, #6B4230 100%);
    border-radius: 16px;
    padding: 1.75rem 2rem;
    color: #FFFFFF;
    margin-bottom: 1.2rem;
    box-shadow: 0 4px 14px rgba(74, 44, 42, 0.18);
}
.hero-eyebrow {
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #F3D7B6;
    margin-bottom: 0.5rem;
}
.hero-headline {
    font-size: 1.7rem;
    font-weight: 800;
    color: #FFFFFF;
    margin: 0 0 0.7rem 0;
    line-height: 1.2;
    letter-spacing: -0.02em;
}
.hero-meta {
    font-size: 0.88rem;
    color: #EFE2D3;
    font-weight: 500;
}

/* Kartu KPI Putih */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E8E1D9;
    border-radius: 14px;
    padding: 1.2rem 1.35rem;
    height: 100%;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}
.kpi-label {
    font-size: 0.85rem;
    font-weight: 500;
    color: #7A6E65;
    margin-bottom: 0.5rem;
}
.kpi-value {
    font-size: 2rem;
    font-weight: 800;
    color: #231B16;
    line-height: 1.1;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
}
.kpi-sub {
    font-size: 0.78rem;
    color: #B86B35;
    font-weight: 600;
    margin-top: 0.35rem;
}

/* Panel / Kartu Evaluasi */
.panel-card {
    background: #FFFFFF;
    border: 1px solid #E8E1D9;
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin-top: 1rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}
.panel-title {
    font-size: 1.12rem;
    font-weight: 700;
    color: #231B16;
    margin: 0 0 0.25rem 0;
}
.panel-subtitle {
    font-size: 0.86rem;
    color: #7A6E65;
    margin: 0 0 1.15rem 0;
    padding-bottom: 0.85rem;
    border-bottom: 1px solid #E8E1D9;
}

/* Metric Progress Bar */
.metric-row {
    margin-bottom: 1.2rem;
}
.metric-row:last-child {
    margin-bottom: 0.2rem;
}
.metric-label {
    font-size: 0.85rem;
    font-weight: 500;
    color: #7A6E65;
    margin-bottom: 0.25rem;
}
.metric-val {
    font-size: 1.85rem;
    font-weight: 800;
    color: #231B16;
    line-height: 1.15;
    margin-bottom: 0.5rem;
    font-variant-numeric: tabular-nums;
}
.progress-track {
    width: 100%;
    height: 10px;
    background: #EFE7DE;
    border-radius: 999px;
    overflow: hidden;
}
.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #9F5A29 0%, #C97E42 100%);
    border-radius: 999px;
}

/* Bar Distribusi Horizontal */
.dist-row {
    margin-bottom: 0.85rem;
}
.dist-head {
    display: flex;
    justify-content: space-between;
    font-size: 0.86rem;
    margin-bottom: 0.3rem;
}
.dist-name {
    font-weight: 600;
    color: #2E241E;
}
.dist-score {
    font-weight: 700;
    color: #231B16;
    font-variant-numeric: tabular-nums;
}

/* Badge Status */
.badge-priority {
    display: inline-block;
    background: #F6E9DC;
    color: #8C471B;
    font-size: 0.75rem;
    font-weight: 700;
    padding: 0.2rem 0.6rem;
    border-radius: 999px;
}
.badge-monitor {
    display: inline-block;
    background: #F2EEE9;
    color: #5E534B;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.2rem 0.6rem;
    border-radius: 999px;
}

/* Container tabel / dataframe rapi */
div[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #E8E1D9;
    border-radius: 12px;
    padding: 0.35rem;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ==============================================================================
# KONEKSI & INISIALISASI DATABASE SQLITE
# ==============================================================================
def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def run_query(query, params=(), fetch=False):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    if fetch:
        rows = [dict(row) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return rows
    conn.commit()
    cursor.close()
    conn.close()


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS tb_kriteria (
            id_kriteria INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_kriteria TEXT NOT NULL UNIQUE,
            nama_kriteria TEXT NOT NULL,
            atribut TEXT CHECK(atribut IN ('benefit', 'cost')) NOT NULL,
            bobot REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS tb_alternatif (
            id_alternatif INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_alternatif TEXT NOT NULL UNIQUE,
            nama_supplier TEXT NOT NULL,
            kontak TEXT,
            alamat TEXT
        );

        CREATE TABLE IF NOT EXISTS tb_penilaian (
            id_penilaian INTEGER PRIMARY KEY AUTOINCREMENT,
            id_alternatif INTEGER NOT NULL,
            id_kriteria INTEGER NOT NULL,
            nilai REAL NOT NULL,
            UNIQUE(id_alternatif, id_kriteria),
            FOREIGN KEY (id_alternatif) REFERENCES tb_alternatif(id_alternatif) ON DELETE CASCADE,
            FOREIGN KEY (id_kriteria) REFERENCES tb_kriteria(id_kriteria) ON DELETE CASCADE
        );
        """
    )

    cur.execute("SELECT COUNT(*) FROM tb_kriteria")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO tb_kriteria (kode_kriteria, nama_kriteria, atribut, bobot) VALUES (?, ?, ?, ?)",
            [
                ("C1", "Harga Bahan Baku (per kg/paket)", "cost", 0.35),
                ("C2", "Kualitas & Kesegaran Bahan (Skala 1-100)", "benefit", 0.30),
                ("C3", "Ketepatan Waktu Pengiriman (Skala 1-100)", "benefit", 0.20),
                ("C4", "Jarak Lokasi Supplier (km)", "cost", 0.15),
            ],
        )
        cur.executemany(
            "INSERT INTO tb_alternatif (kode_alternatif, nama_supplier, kontak, alamat) VALUES (?, ?, ?, ?)",
            [
                ("A1", "PT Nusantara Roastery", "0812-3456-7890", "Jl. Pemuda No. 45, Semarang"),
                ("A2", "CV Mitra Pangan Sejahtera", "0813-9876-5432", "Jl. Majapahit No. 112, Semarang"),
                ("A3", "UD Sumber Kopi & Susu", "0857-1122-3344", "Jl. Pandanaran No. 88, Semarang"),
                ("A4", "Toko Grosir Barista Jaya", "0821-5566-7788", "Jl. Gajahmada No. 30, Semarang"),
                ("A5", "PT Prima Bahan Kuliner", "0896-4433-2211", "Jl. Kaligawe Raya No. 19, Semarang"),
            ],
        )
        cur.executemany(
            "INSERT INTO tb_penilaian (id_alternatif, id_kriteria, nilai) VALUES (?, ?, ?)",
            [
                (1, 1, 85000), (1, 2, 90), (1, 3, 88), (1, 4, 4.5),
                (2, 1, 78000), (2, 2, 80), (2, 3, 82), (2, 4, 7.0),
                (3, 1, 82000), (3, 2, 92), (3, 3, 85), (3, 4, 3.2),
                (4, 1, 75000), (4, 2, 75), (4, 3, 78), (4, 4, 6.0),
                (5, 1, 88000), (5, 2, 95), (5, 3, 92), (5, 4, 9.5),
            ],
        )
    conn.commit()
    cur.close()
    conn.close()


init_db()


# ==============================================================================
# ENGINE PERHITUNGAN SAW, ANALISIS SENSITIVITAS & EVALUASI
# ==============================================================================
def build_matrices(alt_all, kriteria_all, nilai_all):
    map_n = {(n["id_alternatif"], n["id_kriteria"]): float(n["nilai"]) for n in nilai_all}
    rows = []
    for a in alt_all:
        row = {"Kode": a["kode_alternatif"], "Nama Supplier": a["nama_supplier"]}
        for k in kriteria_all:
            row[k["kode_kriteria"]] = map_n.get((a["id_alternatif"], k["id_kriteria"]), 0.0)
        rows.append(row)
    df_x = pd.DataFrame(rows)

    df_r = df_x.copy()
    for k in kriteria_all:
        col = k["kode_kriteria"]
        if k["atribut"] == "benefit":
            max_val = df_x[col].max()
            df_r[col] = df_x[col] / max_val if max_val > 0 else 0.0
        else:
            pos_vals = df_x[col][df_x[col] > 0]
            if not pos_vals.empty:
                min_val = pos_vals.min()
                df_r[col] = df_x[col].apply(lambda v: min_val / v if v > 0 else 0.0)
            else:
                df_r[col] = 0.0
    return df_x, df_r


def compute_saw(df_r, kriteria_all, weights_dict, top_k=3):
    # Normalisasi bobot ke total 1.0 jika tidak tepat 1.0
    raw_sum = sum(max(0.0, float(weights_dict.get(k["kode_kriteria"], 0.0))) for k in kriteria_all)
    if raw_sum <= 0:
        eff_w = {k["kode_kriteria"]: 1.0 / len(kriteria_all) for k in kriteria_all}
    else:
        eff_w = {k["kode_kriteria"]: max(0.0, float(weights_dict.get(k["kode_kriteria"], 0.0))) / raw_sum for k in kriteria_all}

    df_out = df_r[["Kode", "Nama Supplier"]].copy()
    scores = []
    contrib_rows = []
    for _, row in df_r.iterrows():
        c_row = {"Kode": row["Kode"], "Nama Supplier": row["Nama Supplier"]}
        total = 0.0
        for k in kriteria_all:
            code = k["kode_kriteria"]
            contrib = float(row[code]) * eff_w[code]
            c_row[code] = round(contrib, 4)
            total += contrib
        scores.append(round(total, 6))
        c_row["Total"] = round(total, 4)
        contrib_rows.append(c_row)

    df_out["Skor SAW"] = [round(s, 4) for s in scores]
    df_out["_score_exact"] = scores
    # Tie-breaker deterministik memakai Kode (sama seperti ID di metode AIDSS)
    df_out = df_out.sort_values(by=["_score_exact", "Kode"], ascending=[False, True]).reset_index(drop=True)
    df_out.index += 1
    df_out.insert(0, "Peringkat", df_out.index)
    df_out["Status"] = ["Prioritas" if r <= top_k else "Monitoring" for r in df_out["Peringkat"]]
    df_out = df_out.drop(columns=["_score_exact"])

    df_contrib = pd.DataFrame(contrib_rows)
    return df_out, df_contrib, eff_w


def spearman_corr(rank_a, rank_b):
    """Hitung Spearman Rank Correlation antar dua pemetaan Kode -> peringkat unik."""
    keys = list(rank_a.keys())
    n = len(keys)
    if n < 2:
        return 1.0
    d2 = sum((rank_a[k] - rank_b[k]) ** 2 for k in keys)
    return 1.0 - (6.0 * d2) / (n * (n ** 2 - 1))


def top_k_overlap(df_base, df_test, top_k):
    k_eff = max(1, min(top_k, len(df_base)))
    s_base = set(df_base.head(k_eff)["Kode"].tolist())
    s_test = set(df_test.head(k_eff)["Kode"].tolist())
    return len(s_base.intersection(s_test)) / k_eff


def run_sensitivity(df_r, kriteria_all, base_weights, top_k):
    df_base, _, _ = compute_saw(df_r, kriteria_all, base_weights, top_k=top_k)
    base_rank = {row["Kode"]: int(row["Peringkat"]) for _, row in df_base.iterrows()}

    deltas = [-0.30, -0.20, -0.10, 0.10, 0.20, 0.30]
    rows = []
    for k in kriteria_all:
        code = k["kode_kriteria"]
        for d in deltas:
            new_raw = {kk["kode_kriteria"]: float(base_weights[kk["kode_kriteria"]]) for kk in kriteria_all}
            new_raw[code] = max(0.0, new_raw[code] * (1.0 + d))
            df_test, _, eff_w = compute_saw(df_r, kriteria_all, new_raw, top_k=top_k)
            test_rank = {row["Kode"]: int(row["Peringkat"]) for _, row in df_test.iterrows()}
            rho = spearman_corr(base_rank, test_rank)
            overlap = top_k_overlap(df_base, df_test, top_k)
            top1_same = df_test.iloc[0]["Kode"] == df_base.iloc[0]["Kode"]
            rows.append(
                {
                    "Kriteria": code,
                    "Delta": f"{int(d * 100):+d}%",
                    "DeltaNum": int(d * 100),
                    "Skenario": f"{code} {int(d * 100):+d}%",
                    "Bobot Efektif": round(eff_w[code], 4),
                    "Spearman": round(rho, 5),
                    "Top-K Overlap (%)": round(overlap * 100, 2),
                    "Juara 1": f"{df_test.iloc[0]['Kode']} — {df_test.iloc[0]['Nama Supplier']}",
                    "Juara Tetap": "Ya" if top1_same else "Berubah",
                }
            )
    return pd.DataFrame(rows)


def fmt_rupiah_or_num(val, col_name=""):
    if abs(val) >= 1000:
        return f"{val:,.0f}".replace(",", ".")
    return f"{val:.2f}".rstrip("0").rstrip(".")


def fmt_id_num(val, digits=4):
    return f"{val:.{digits}f}".replace(".", ",")


# ==============================================================================
# AMBIL DATA DARI DATABASE
# ==============================================================================
kriteria_all = run_query("SELECT * FROM tb_kriteria ORDER BY kode_kriteria", fetch=True)
alt_all = run_query("SELECT * FROM tb_alternatif ORDER BY kode_alternatif", fetch=True)
nilai_all = run_query("SELECT * FROM tb_penilaian", fetch=True)

total_bobot = sum(float(k["bobot"]) for k in kriteria_all)
base_weights = {k["kode_kriteria"]: float(k["bobot"]) for k in kriteria_all}
data_ready = bool(kriteria_all and alt_all and nilai_all)

# Default kapasitas prioritas (Top-K)
default_k = min(3, max(1, len(alt_all)))
if "top_k" not in st.session_state:
    st.session_state["top_k"] = default_k
if st.session_state["top_k"] > max(1, len(alt_all)):
    st.session_state["top_k"] = max(1, len(alt_all))

# ==============================================================================
# SIDEBAR NAVIGASI
# ==============================================================================
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-brand-title">SPK<span class="sidebar-brand-accent">CAFE</span></div>
            <div class="sidebar-brand-sub">Supplier Intelligence</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    MENU_OPTIONS = [
        "Dashboard",
        "Data & Kriteria",
        "Supplier & Nilai",
        "Ranking Prioritas",
        "Analisis Sensitivitas",
        "Perbandingan Model",
        "Ekspor CSV",
    ]
    menu = st.radio("Navigasi", MENU_OPTIONS, label_visibility="collapsed")

    if abs(total_bobot - 1.0) < 1e-4:
        st.markdown(
            f'<div class="sidebar-status sidebar-status-ok">✓ Total Bobot: <b>{total_bobot:.2f}</b> (Valid)</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="sidebar-status sidebar-status-warn">⚠ Total Bobot: <b>{total_bobot:.2f}</b> (disarankan 1,00)</div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="sidebar-version">SAW Supplier Lab v2.0</div>',
        unsafe_allow_html=True,
    )

# Pre-compute SAW & Sensitivitas untuk Dashboard / Ekspor
if data_ready:
    df_x, df_r = build_matrices(alt_all, kriteria_all, nilai_all)
    top_k_val = st.session_state["top_k"]
    df_rank_base, df_contrib_base, eff_w_base = compute_saw(df_r, kriteria_all, base_weights, top_k=top_k_val)
    df_sens_base = run_sensitivity(df_r, kriteria_all, base_weights, top_k=top_k_val)
    min_spearman = float(df_sens_base["Spearman"].min()) if not df_sens_base.empty else 1.0
    min_overlap = float(df_sens_base["Top-K Overlap (%)"].min()) if not df_sens_base.empty else 100.0
else:
    df_x = df_r = df_rank_base = df_contrib_base = df_sens_base = pd.DataFrame()
    eff_w_base = {}
    min_spearman = 1.0
    min_overlap = 100.0

# ==============================================================================
# HALAMAN 1: DASHBOARD
# ==============================================================================
if menu == "Dashboard":
    st.markdown('<div class="page-title">Ringkasan Sistem</div>', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="hero-eyebrow">Supplier Selection</div>
            <div class="hero-headline">Data supplier menjadi prioritas keputusan.</div>
            <div class="hero-meta">SAW · Sensitivity Analysis · {len(kriteria_all)} Kriteria · {len(alt_all)} Alternatif</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Total supplier</div>
                <div class="kpi-value">{len(alt_all)}</div>
                <div class="kpi-sub">Alternatif aktif</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Kriteria penilaian</div>
                <div class="kpi-value">{len(kriteria_all)}</div>
                <div class="kpi-sub">Total bobot {fmt_id_num(total_bobot, 2)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Kapasitas prioritas</div>
                <div class="kpi-value">{st.session_state["top_k"]}</div>
                <div class="kpi-sub">Top-{st.session_state["top_k"]} supplier utama</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k4:
        top_score = float(df_rank_base.iloc[0]["Skor SAW"]) if data_ready else 0.0
        top_code = df_rank_base.iloc[0]["Kode"] if data_ready else "-"
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Skor SAW tertinggi</div>
                <div class="kpi-value">{fmt_id_num(top_score, 4)}</div>
                <div class="kpi-sub">Peringkat #1 ({top_code})</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if data_ready:
        col_left, col_right = st.columns([1, 1.15])
        with col_left:
            sp_pct = max(0.0, min(100.0, min_spearman * 100.0))
            ov_pct = max(0.0, min(100.0, min_overlap))
            st.markdown(
                f"""
                <div class="panel-card">
                    <div class="panel-title">Hasil evaluasi kestabilan SAW</div>
                    <div class="panel-subtitle">Uji sensitivitas {len(df_sens_base)} skenario (±10%, ±20%, ±30%)</div>
                    <div class="metric-row">
                        <div class="metric-label">Spearman Rank minimum</div>
                        <div class="metric-val">{fmt_id_num(min_spearman, 4)}</div>
                        <div class="progress-track"><div class="progress-fill" style="width:{sp_pct:.1f}%"></div></div>
                    </div>
                    <div class="metric-row">
                        <div class="metric-label">Top-{st.session_state["top_k"]} Overlap minimum</div>
                        <div class="metric-val">{fmt_id_num(min_overlap, 2)}%</div>
                        <div class="progress-track"><div class="progress-fill" style="width:{ov_pct:.1f}%"></div></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_right:
            dist_items = ""
            max_s = max(float(df_rank_base["Skor SAW"].max()), 0.0001)
            for _, row in df_rank_base.iterrows():
                pct = (float(row["Skor SAW"]) / max_s) * 100.0
                badge = (
                    '<span class="badge-priority">Prioritas</span>'
                    if row["Status"] == "Prioritas"
                    else '<span class="badge-monitor">Monitoring</span>'
                )
                dist_items += f"""
                <div class="dist-row">
                    <div class="dist-head">
                        <span class="dist-name">#{int(row["Peringkat"])} {row["Nama Supplier"]} &nbsp;{badge}</span>
                        <span class="dist-score">{fmt_id_num(float(row["Skor SAW"]), 4)}</span>
                    </div>
                    <div class="progress-track"><div class="progress-fill" style="width:{pct:.1f}%"></div></div>
                </div>
                """
            st.markdown(
                f"""
                <div class="panel-card">
                    <div class="panel-title">Distribusi skor preferensi supplier</div>
                    <div class="panel-subtitle">Peringkat berdasarkan bobot aktif saat ini</div>
                    {dist_items}
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("Data belum lengkap. Silakan lengkapi kriteria, supplier, dan penilaian terlebih dahulu.")

# ==============================================================================
# HALAMAN 2: DATA & KRITERIA (CRUD KRITERIA)
# ==============================================================================
elif menu == "Data & Kriteria":
    st.markdown('<div class="page-title">Data & Kriteria Penilaian</div>', unsafe_allow_html=True)

    c_info1, c_info2 = st.columns([2, 1])
    with c_info1:
        df_krit_show = pd.DataFrame(kriteria_all)
        if not df_krit_show.empty:
            df_krit_show = df_krit_show.rename(
                columns={
                    "kode_kriteria": "Kode",
                    "nama_kriteria": "Nama Kriteria",
                    "atribut": "Atribut",
                    "bobot": "Bobot",
                }
            )[["Kode", "Nama Kriteria", "Atribut", "Bobot"]]
            df_krit_show["Atribut"] = df_krit_show["Atribut"].str.upper()
            st.dataframe(df_krit_show, use_container_width=True, hide_index=True)
        else:
            st.info("Belum ada data kriteria.")
    with c_info2:
        benefit_cnt = sum(1 for k in kriteria_all if k["atribut"] == "benefit")
        cost_cnt = sum(1 for k in kriteria_all if k["atribut"] == "cost")
        status_bobot = "Valid (1,00)" if abs(total_bobot - 1.0) < 1e-4 else "Perlu disesuaikan ke 1,00"
        st.markdown(
            f"""
            <div class="panel-card" style="margin-top:0;">
                <div class="panel-title">Ringkasan Bobot</div>
                <div class="panel-subtitle">{status_bobot}</div>
                <div class="metric-row">
                    <div class="metric-label">Total bobot aktif</div>
                    <div class="metric-val">{fmt_id_num(total_bobot, 2)}</div>
                    <div class="progress-track"><div class="progress-fill" style="width:{min(100, total_bobot*100):.0f}%"></div></div>
                </div>
                <div style="font-size:0.86rem; color:#475569; margin-top:0.75rem;">
                    Benefit: <b>{benefit_cnt}</b> &nbsp;·&nbsp; Cost: <b>{cost_cnt}</b>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    tab_add, tab_edit, tab_del = st.tabs(["Tambah Kriteria", "Ubah Kriteria", "Hapus Kriteria"])

    with tab_add:
        with st.form("form_tambah_kriteria"):
            col1, col2, col3, col4 = st.columns([1, 2.5, 1.2, 1.2])
            kode = col1.text_input("Kode (misal: C5)").strip().upper()
            nama = col2.text_input("Nama Kriteria").strip()
            atribut = col3.selectbox("Atribut", ["benefit", "cost"])
            bobot = col4.number_input("Bobot", min_value=0.01, max_value=1.00, value=0.10, step=0.05)
            if st.form_submit_button("Simpan Kriteria", type="primary"):
                if kode and nama:
                    try:
                        run_query(
                            "INSERT INTO tb_kriteria (kode_kriteria, nama_kriteria, atribut, bobot) VALUES (?, ?, ?, ?)",
                            (kode, nama, atribut, bobot),
                        )
                        st.success(f"Kriteria {kode} berhasil ditambahkan.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menyimpan: {e}")
                else:
                    st.warning("Kode dan nama kriteria wajib diisi.")

    with tab_edit:
        if kriteria_all:
            pilihan_k = st.selectbox(
                "Pilih Kriteria:",
                kriteria_all,
                format_func=lambda x: f"{x['kode_kriteria']} — {x['nama_kriteria']}",
                key="edit_k_sel",
            )
            with st.form("form_edit_krit"):
                col1, col2, col3 = st.columns([2.5, 1.2, 1.2])
                e_nama = col1.text_input("Nama Kriteria", value=pilihan_k["nama_kriteria"])
                e_attr = col2.selectbox("Atribut", ["benefit", "cost"], index=0 if pilihan_k["atribut"] == "benefit" else 1)
                e_bobot = col3.number_input("Bobot", min_value=0.01, max_value=1.00, value=float(pilihan_k["bobot"]), step=0.05)
                if st.form_submit_button("Update Kriteria", type="primary"):
                    run_query(
                        "UPDATE tb_kriteria SET nama_kriteria=?, atribut=?, bobot=? WHERE id_kriteria=?",
                        (e_nama.strip(), e_attr, e_bobot, pilihan_k["id_kriteria"]),
                    )
                    st.success("Kriteria berhasil diperbarui.")
                    st.rerun()
        else:
            st.info("Belum ada kriteria yang dapat diubah.")

    with tab_del:
        if kriteria_all:
            pilih_hapus_k = st.selectbox(
                "Pilih Kriteria yang Akan Dihapus:",
                kriteria_all,
                format_func=lambda x: f"{x['kode_kriteria']} — {x['nama_kriteria']}",
                key="del_k_sel",
            )
            st.warning("Menghapus kriteria akan ikut menghapus seluruh nilai penilaian pada kriteria tersebut.")
            if st.button("Hapus Kriteria Terpilih", type="primary"):
                run_query("DELETE FROM tb_kriteria WHERE id_kriteria=?", (pilih_hapus_k["id_kriteria"],))
                st.success("Kriteria dihapus.")
                st.rerun()

# ==============================================================================
# HALAMAN 3: SUPPLIER & NILAI (CRUD ALTERNATIF + PENILAIAN + IMPOR CSV)
# ==============================================================================
elif menu == "Supplier & Nilai":
    st.markdown('<div class="page-title">Manajemen Supplier & Nilai Penilaian</div>', unsafe_allow_html=True)

    tab_sup, tab_nilai, tab_csv = st.tabs(["Data Supplier (CRUD)", "Input Nilai per Supplier", "Impor CSV (Opsional)"])

    with tab_sup:
        df_alt_show = pd.DataFrame(alt_all)
        if not df_alt_show.empty:
            df_alt_show = df_alt_show.rename(
                columns={
                    "kode_alternatif": "Kode",
                    "nama_supplier": "Nama Supplier",
                    "kontak": "Kontak",
                    "alamat": "Alamat",
                }
            )[["Kode", "Nama Supplier", "Kontak", "Alamat"]]
            st.dataframe(df_alt_show, use_container_width=True, hide_index=True)

        c_add, c_edit, c_del = st.columns([1.1, 1.1, 0.9])
        with c_add:
            with st.expander("Tambah Supplier Baru", expanded=False):
                with st.form("form_tambah_alt"):
                    a_kode = st.text_input("Kode (misal: A6)").strip().upper()
                    a_nama = st.text_input("Nama Supplier").strip()
                    a_kontak = st.text_input("Kontak / Telepon").strip()
                    a_alamat = st.text_input("Alamat").strip()
                    if st.form_submit_button("Simpan Supplier", type="primary"):
                        if a_kode and a_nama:
                            try:
                                run_query(
                                    "INSERT INTO tb_alternatif (kode_alternatif, nama_supplier, kontak, alamat) VALUES (?, ?, ?, ?)",
                                    (a_kode, a_nama, a_kontak, a_alamat),
                                )
                                st.success(f"Supplier {a_kode} ditambahkan.")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Gagal menyimpan: {e}")
                        else:
                            st.warning("Kode dan nama supplier wajib diisi.")

        with c_edit:
            with st.expander("Ubah Data Supplier", expanded=False):
                if alt_all:
                    pilih_e = st.selectbox(
                        "Pilih Supplier:",
                        alt_all,
                        format_func=lambda x: f"{x['kode_alternatif']} — {x['nama_supplier']}",
                        key="edit_alt_sel",
                    )
                    with st.form("form_edit_alt"):
                        ea_nama = st.text_input("Nama Supplier", value=pilih_e["nama_supplier"])
                        ea_kontak = st.text_input("Kontak", value=pilih_e["kontak"] or "")
                        ea_alamat = st.text_input("Alamat", value=pilih_e["alamat"] or "")
                        if st.form_submit_button("Update Supplier", type="primary"):
                            run_query(
                                "UPDATE tb_alternatif SET nama_supplier=?, kontak=?, alamat=? WHERE id_alternatif=?",
                                (ea_nama.strip(), ea_kontak.strip(), ea_alamat.strip(), pilih_e["id_alternatif"]),
                            )
                            st.success("Data supplier diperbarui.")
                            st.rerun()

        with c_del:
            with st.expander("Hapus Supplier", expanded=False):
                if alt_all:
                    pilih_a = st.selectbox(
                        "Pilih Supplier:",
                        alt_all,
                        format_func=lambda x: f"{x['kode_alternatif']} — {x['nama_supplier']}",
                        key="del_alt_sel",
                    )
                    if st.button("Hapus Supplier", type="primary"):
                        run_query("DELETE FROM tb_alternatif WHERE id_alternatif=?", (pilih_a["id_alternatif"],))
                        st.success("Supplier dihapus.")
                        st.rerun()

    with tab_nilai:
        if not alt_all or not kriteria_all:
            st.info("Pastikan data kriteria dan supplier sudah tersedia terlebih dahulu.")
        else:
            pilih_sup = st.selectbox(
                "Pilih Supplier yang Akan Dinilai:",
                alt_all,
                format_func=lambda x: f"{x['kode_alternatif']} — {x['nama_supplier']}",
            )
            existing = run_query(
                "SELECT id_kriteria, nilai FROM tb_penilaian WHERE id_alternatif=?",
                (pilih_sup["id_alternatif"],),
                fetch=True,
            )
            map_nilai = {row["id_kriteria"]: float(row["nilai"]) for row in existing}

            with st.form("form_nilai"):
                cols = st.columns(2)
                input_values = {}
                for i, k in enumerate(kriteria_all):
                    default_val = map_nilai.get(k["id_kriteria"], 0.0)
                    input_values[k["id_kriteria"]] = cols[i % 2].number_input(
                        f"{k['kode_kriteria']} — {k['nama_kriteria']} [{k['atribut'].upper()}]",
                        min_value=0.0,
                        value=default_val,
                        step=1.0,
                    )
                if st.form_submit_button("Simpan Nilai Penilaian", type="primary"):
                    for id_k, val in input_values.items():
                        run_query(
                            """INSERT INTO tb_penilaian (id_alternatif, id_kriteria, nilai)
                               VALUES (?, ?, ?)
                               ON CONFLICT(id_alternatif, id_kriteria) DO UPDATE SET nilai=excluded.nilai""",
                            (pilih_sup["id_alternatif"], id_k, val),
                        )
                    st.success(f"Nilai untuk {pilih_sup['nama_supplier']} berhasil disimpan.")
                    st.rerun()

            if data_ready:
                st.markdown("#### Matriks Penilaian Saat Ini")
                st.dataframe(df_x, use_container_width=True, hide_index=True)

    with tab_csv:
        st.write(
            "Anda juga dapat mengimpor data supplier dan nilai secara massal memakai file CSV "
            "dengan kolom: `Kode`, `Nama Supplier`, `Kontak`, `Alamat`, ditambah kolom kode kriteria aktif "
            f"({', '.join(k['kode_kriteria'] for k in kriteria_all)})."
        )
        uploaded = st.file_uploader("Pilih file CSV supplier", type=["csv"])
        if uploaded is not None:
            try:
                df_up = pd.read_csv(uploaded)
                st.dataframe(df_up, use_container_width=True, hide_index=True)
                if st.button("Proses & Simpan CSV ke Database", type="primary"):
                    req_cols = {"Kode", "Nama Supplier"} | {k["kode_kriteria"] for k in kriteria_all}
                    if not req_cols.issubset(set(df_up.columns)):
                        st.error(f"Kolom wajib belum lengkap. Kolom yang dibutuhkan: {', '.join(sorted(req_cols))}")
                    else:
                        for _, row in df_up.iterrows():
                            kode_a = str(row["Kode"]).strip().upper()
                            nama_a = str(row["Nama Supplier"]).strip()
                            kontak_a = str(row["Kontak"]).strip() if "Kontak" in df_up.columns and pd.notna(row["Kontak"]) else ""
                            alamat_a = str(row["Alamat"]).strip() if "Alamat" in df_up.columns and pd.notna(row["Alamat"]) else ""
                            run_query(
                                """INSERT INTO tb_alternatif (kode_alternatif, nama_supplier, kontak, alamat)
                                   VALUES (?, ?, ?, ?)
                                   ON CONFLICT(kode_alternatif) DO UPDATE SET
                                   nama_supplier=excluded.nama_supplier, kontak=excluded.kontak, alamat=excluded.alamat""",
                                (kode_a, nama_a, kontak_a, alamat_a),
                            )
                            alt_row = run_query(
                                "SELECT id_alternatif FROM tb_alternatif WHERE kode_alternatif=?",
                                (kode_a,),
                                fetch=True,
                            )[0]
                            for k in kriteria_all:
                                val = float(row[k["kode_kriteria"]])
                                run_query(
                                    """INSERT INTO tb_penilaian (id_alternatif, id_kriteria, nilai)
                                       VALUES (?, ?, ?)
                                       ON CONFLICT(id_alternatif, id_kriteria) DO UPDATE SET nilai=excluded.nilai""",
                                    (alt_row["id_alternatif"], k["id_kriteria"], val),
                                )
                        st.success("Data CSV berhasil diimpor ke database.")
                        st.rerun()
            except Exception as e:
                st.error(f"Gagal membaca file CSV: {e}")

# ==============================================================================
# HALAMAN 4: RANKING PRIORITAS (DENGAN SIMULASI BOBOT & KAPASITAS TOP-K)
# ==============================================================================
elif menu == "Ranking Prioritas":
    st.markdown('<div class="page-title">Ranking Prioritas & Simulasi Bobot SAW</div>', unsafe_allow_html=True)

    if not data_ready:
        st.warning("Data belum lengkap untuk dihitung.")
    else:
        with st.expander("Simulasi Bobot & Kapasitas Prioritas (Tidak mengubah database)", expanded=True):
            sim_cols = st.columns(len(kriteria_all))
            sim_weights = {}
            for i, k in enumerate(kriteria_all):
                sim_weights[k["kode_kriteria"]] = sim_cols[i].slider(
                    f"{k['kode_kriteria']} ({k['atribut'].upper()})",
                    min_value=0.0,
                    max_value=1.0,
                    value=float(k["bobot"]),
                    step=0.05,
                    key=f"sim_{k['kode_kriteria']}",
                )
            col_k, col_sum = st.columns([1.2, 2])
            new_top_k = col_k.selectbox(
                "Kapasitas Supplier Prioritas (Top-K):",
                options=list(range(1, len(alt_all) + 1)),
                index=st.session_state["top_k"] - 1,
            )
            st.session_state["top_k"] = new_top_k
            sum_sim = sum(sim_weights.values())
            if abs(sum_sim - 1.0) < 1e-4:
                col_sum.success(f"Total bobot simulasi: {sum_sim:.2f} (seimbang)")
            else:
                col_sum.info(f"Total bobot simulasi: {sum_sim:.2f} — otomatis dinormalisasi ulang ke 1,00 saat perhitungan.")

        df_sim_rank, df_sim_contrib, eff_w_sim = compute_saw(df_r, kriteria_all, sim_weights, top_k=new_top_k)

        terbaik = df_sim_rank.iloc[0]
        st.markdown(
            f"""
            <div class="hero-banner" style="padding:1.25rem 1.6rem;">
                <div class="hero-eyebrow">Rekomendasi Utama (Peringkat #1)</div>
                <div class="hero-headline" style="font-size:1.45rem; margin-bottom:0.3rem;">{terbaik['Nama Supplier']} ({terbaik['Kode']})</div>
                <div class="hero-meta">Skor preferensi SAW: <b>{fmt_id_num(float(terbaik['Skor SAW']), 4)}</b> · Status: {terbaik['Status']} (Top-{new_top_k})</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tab_rank, tab_x, tab_r, tab_c = st.tabs(
            ["Hasil Ranking", "Matriks Awal (X)", "Matriks Normalisasi (R)", "Kontribusi Bobot"]
        )
        with tab_rank:
            c1, c2 = st.columns([1.25, 1])
            with c1:
                st.dataframe(
                    df_sim_rank.style.format({"Skor SAW": "{:.4f}"}),
                    use_container_width=True,
                    hide_index=True,
                )
            with c2:
                st.bar_chart(df_sim_rank.set_index("Nama Supplier")["Skor SAW"], color="#B86B35")
        with tab_x:
            st.dataframe(df_x, use_container_width=True, hide_index=True)
        with tab_r:
            st.dataframe(
                df_r.style.format({k["kode_kriteria"]: "{:.4f}" for k in kriteria_all}),
                use_container_width=True,
                hide_index=True,
            )
        with tab_c:
            st.caption("Nilai bobot efektif: " + " · ".join(f"{k}: {eff_w_sim[k]:.4f}" for k in eff_w_sim))
            fmt_c = {k["kode_kriteria"]: "{:.4f}" for k in kriteria_all}
            fmt_c["Total"] = "{:.4f}"
            st.dataframe(df_sim_contrib.style.format(fmt_c), use_container_width=True, hide_index=True)

# ==============================================================================
# HALAMAN 5: ANALISIS SENSITIVITAS (ONE-AT-A-TIME ±10%, ±20%, ±30%)
# ==============================================================================
elif menu == "Analisis Sensitivitas":
    st.markdown('<div class="page-title">Analisis Sensitivitas Bobot (One-at-a-Time)</div>', unsafe_allow_html=True)

    if not data_ready:
        st.warning("Data belum lengkap untuk dianalisis.")
    else:
        st.caption(
            f"Menguji perubahan satu bobot kriteria sebesar ±10%, ±20%, dan ±30% lalu menormalisasi ulang seluruh bobot "
            f"(total {len(df_sens_base)} skenario pada kapasitas Top-{st.session_state['top_k']})."
        )

        k1, k2, k3 = st.columns(3)
        with k1:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">Jumlah skenario uji</div>
                    <div class="kpi-value">{len(df_sens_base)}</div>
                    <div class="kpi-sub">6 variasi per kriteria</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k2:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">Spearman minimum</div>
                    <div class="kpi-value">{fmt_id_num(min_spearman, 4)}</div>
                    <div class="kpi-sub">Kestabilan urutan keseluruhan</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">Top-{st.session_state["top_k"]} Overlap minimum</div>
                    <div class="kpi-value">{fmt_id_num(min_overlap, 2)}%</div>
                    <div class="kpi-sub">Kestabilan kelompok prioritas</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

        # Grafik garis Top-K Overlap & Spearman per perubahan persen
        c_g1, c_g2 = st.columns(2)
        with c_g1:
            st.markdown("#### Pengaruh Perubahan Bobot terhadap Top-K Overlap (%)")
            piv_ov = df_sens_base.pivot(index="DeltaNum", columns="Kriteria", values="Top-K Overlap (%)")
            piv_ov.loc[0] = 100.0
            piv_ov = piv_ov.sort_index()
            st.line_chart(piv_ov)
        with c_g2:
            st.markdown("#### Pengaruh Perubahan Bobot terhadap Spearman Correlation")
            piv_sp = df_sens_base.pivot(index="DeltaNum", columns="Kriteria", values="Spearman")
            piv_sp.loc[0] = 1.0
            piv_sp = piv_sp.sort_index()
            st.line_chart(piv_sp)

        st.markdown("#### Tabel Hasil Pengujian Sensitivitas")
        df_sens_show = df_sens_base[
            ["Skenario", "Bobot Efektif", "Spearman", "Top-K Overlap (%)", "Juara 1", "Juara Tetap"]
        ]
        st.dataframe(
            df_sens_show.style.format(
                {
                    "Bobot Efektif": "{:.4f}",
                    "Spearman": "{:.5f}",
                    "Top-K Overlap (%)": "{:.2f}%",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

# ==============================================================================
# HALAMAN 6: PERBANDINGAN MODEL (BOBOT USULAN VS BOBOT SAMA VS KRITERIA UTAMA)
# ==============================================================================
elif menu == "Perbandingan Model":
    st.markdown('<div class="page-title">Perbandingan Skenario Model Pemeringkatan</div>', unsafe_allow_html=True)

    if not data_ready:
        st.warning("Data belum lengkap untuk dibandingkan.")
    else:
        top_k_val = st.session_state["top_k"]
        c1_code = kriteria_all[0]["kode_kriteria"]

        w_single = {k["kode_kriteria"]: (1.0 if k["kode_kriteria"] == c1_code else 0.0) for k in kriteria_all}
        w_equal = {k["kode_kriteria"]: 1.0 / len(kriteria_all) for k in kriteria_all}

        df_single, _, _ = compute_saw(df_r, kriteria_all, w_single, top_k=top_k_val)
        df_equal, _, _ = compute_saw(df_r, kriteria_all, w_equal, top_k=top_k_val)

        base_rank_map = {r["Kode"]: int(r["Peringkat"]) for _, r in df_rank_base.iterrows()}
        single_rank_map = {r["Kode"]: int(r["Peringkat"]) for _, r in df_single.iterrows()}
        equal_rank_map = {r["Kode"]: int(r["Peringkat"]) for _, r in df_equal.iterrows()}

        comp_summary = pd.DataFrame(
            [
                {
                    "Model": f"Kriteria {c1_code} saja",
                    "Juara #1": f"{df_single.iloc[0]['Kode']} — {df_single.iloc[0]['Nama Supplier']}",
                    "Skor #1": round(float(df_single.iloc[0]["Skor SAW"]), 4),
                    "Spearman vs Usulan": round(spearman_corr(base_rank_map, single_rank_map), 4),
                    f"Top-{top_k_val} Overlap": round(top_k_overlap(df_rank_base, df_single, top_k_val) * 100, 2),
                },
                {
                    "Model": "SAW Bobot Sama",
                    "Juara #1": f"{df_equal.iloc[0]['Kode']} — {df_equal.iloc[0]['Nama Supplier']}",
                    "Skor #1": round(float(df_equal.iloc[0]["Skor SAW"]), 4),
                    "Spearman vs Usulan": round(spearman_corr(base_rank_map, equal_rank_map), 4),
                    f"Top-{top_k_val} Overlap": round(top_k_overlap(df_rank_base, df_equal, top_k_val) * 100, 2),
                },
                {
                    "Model": "SAW Bobot Usulan",
                    "Juara #1": f"{df_rank_base.iloc[0]['Kode']} — {df_rank_base.iloc[0]['Nama Supplier']}",
                    "Skor #1": round(float(df_rank_base.iloc[0]["Skor SAW"]), 4),
                    "Spearman vs Usulan": 1.0000,
                    f"Top-{top_k_val} Overlap": 100.00,
                },
            ]
        )

        st.dataframe(
            comp_summary.style.format(
                {
                    "Skor #1": "{:.4f}",
                    "Spearman vs Usulan": "{:.4f}",
                    f"Top-{top_k_val} Overlap": "{:.2f}%",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("#### Perbandingan Peringkat per Supplier")
        df_pos = pd.DataFrame(
            [
                {
                    "Kode": a["kode_alternatif"],
                    "Nama Supplier": a["nama_supplier"],
                    f"Rank ({c1_code} saja)": single_rank_map[a["kode_alternatif"]],
                    "Rank (Bobot Sama)": equal_rank_map[a["kode_alternatif"]],
                    "Rank (Bobot Usulan)": base_rank_map[a["kode_alternatif"]],
                }
                for a in alt_all
            ]
        ).sort_values("Rank (Bobot Usulan)")
        st.dataframe(df_pos, use_container_width=True, hide_index=True)

        st.markdown("#### Grafik Perbandingan Korelasi Spearman terhadap Bobot Usulan")
        st.bar_chart(comp_summary.set_index("Model")["Spearman vs Usulan"], color="#B86B35")

# ==============================================================================
# HALAMAN 7: EKSPOR CSV
# ==============================================================================
elif menu == "Ekspor CSV":
    st.markdown('<div class="page-title">Ekspor Hasil Perhitungan (CSV)</div>', unsafe_allow_html=True)

    if not data_ready:
        st.warning("Data belum lengkap untuk diekspor.")
    else:
        st.write("Unduh seluruh tabel hasil perhitungan SAW untuk lampiran laporan Bab IV atau pengolahan lanjutan di Excel.")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                """
                <div class="panel-card" style="margin-top:0;">
                    <div class="panel-title">1. Hasil Ranking SAW</div>
                    <div class="panel-subtitle">Peringkat akhir, skor preferensi, dan status prioritas</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.download_button(
                "Unduh hasil_ranking_saw.csv",
                data=df_rank_base.to_csv(index=False).encode("utf-8"),
                file_name="hasil_ranking_saw.csv",
                mime="text/csv",
                use_container_width=True,
            )

            st.markdown(
                """
                <div class="panel-card">
                    <div class="panel-title">3. Matriks Normalisasi (R)</div>
                    <div class="panel-subtitle">Hasil normalisasi benefit/cost seluruh kriteria</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.download_button(
                "Unduh matriks_normalisasi_r.csv",
                data=df_r.to_csv(index=False).encode("utf-8"),
                file_name="matriks_normalisasi_r.csv",
                mime="text/csv",
                use_container_width=True,
            )

        with c2:
            st.markdown(
                """
                <div class="panel-card" style="margin-top:0;">
                    <div class="panel-title">2. Analisis Sensitivitas</div>
                    <div class="panel-subtitle">Hasil seluruh skenario ±10%, ±20%, dan ±30%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.download_button(
                "Unduh analisis_sensitivitas.csv",
                data=df_sens_base.to_csv(index=False).encode("utf-8"),
                file_name="analisis_sensitivitas.csv",
                mime="text/csv",
                use_container_width=True,
            )

            st.markdown(
                """
                <div class="panel-card">
                    <div class="panel-title">4. Matriks Keputusan Awal (X)</div>
                    <div class="panel-subtitle">Data mentah supplier dan nilai per kriteria</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.download_button(
                "Unduh matriks_keputusan_x.csv",
                data=df_x.to_csv(index=False).encode("utf-8"),
                file_name="matriks_keputusan_x.csv",
                mime="text/csv",
                use_container_width=True,
            )