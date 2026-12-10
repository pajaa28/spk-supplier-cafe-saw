import streamlit as st
import pandas as pd
import sqlite3

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="SPK Supplier Cafe - SAW", page_icon="☕", layout="wide")

DB_FILE = "spk_saw_cafe.db"

# --- KONEKSI & INISIALISASI DATABASE SQLITE ---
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
    cur.executescript("""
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
    """)

    # Isi data awal otomatis jika tabel kriteria masih kosong
    cur.execute("SELECT COUNT(*) FROM tb_kriteria")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO tb_kriteria (kode_kriteria, nama_kriteria, atribut, bobot) VALUES (?, ?, ?, ?)",
            [
                ('C1', 'Harga Bahan Baku (per kg/paket)', 'cost', 0.35),
                ('C2', 'Kualitas & Kesegaran Bahan (Skala 1-100)', 'benefit', 0.30),
                ('C3', 'Ketepatan Waktu Pengiriman (Skala 1-100)', 'benefit', 0.20),
                ('C4', 'Jarak Lokasi Supplier (km)', 'cost', 0.15)
            ]
        )
        cur.executemany(
            "INSERT INTO tb_alternatif (kode_alternatif, nama_supplier, kontak, alamat) VALUES (?, ?, ?, ?)",
            [
                ('A1', 'PT Nusantara Roastery', '0812-3456-7890', 'Jl. Pemuda No. 45, Semarang'),
                ('A2', 'CV Mitra Pangan Sejahtera', '0813-9876-5432', 'Jl. Majapahit No. 112, Semarang'),
                ('A3', 'UD Sumber Kopi & Susu', '0857-1122-3344', 'Jl. Pandanaran No. 88, Semarang'),
                ('A4', 'Toko Grosir Barista Jaya', '0821-5566-7788', 'Jl. Gajahmada No. 30, Semarang'),
                ('A5', 'PT Prima Bahan Kuliner', '0896-4433-2211', 'Jl. Kaligawe Raya No. 19, Semarang')
            ]
        )
        cur.executemany(
            "INSERT INTO tb_penilaian (id_alternatif, id_kriteria, nilai) VALUES (?, ?, ?)",
            [
                (1, 1, 85000), (1, 2, 90), (1, 3, 88), (1, 4, 4.5),
                (2, 1, 78000), (2, 2, 80), (2, 3, 82), (2, 4, 7.0),
                (3, 1, 82000), (3, 2, 92), (3, 3, 85), (3, 4, 3.2),
                (4, 1, 75000), (4, 2, 75), (4, 3, 78), (4, 4, 6.0),
                (5, 1, 88000), (5, 2, 95), (5, 3, 92), (5, 4, 9.5)
            ]
        )
    conn.commit()
    cur.close()
    conn.close()

init_db()

# --- SIDEBAR NAVIGASI ---
st.sidebar.title("☕ SPK Supplier Cafe")
st.sidebar.caption("Metode Simple Additive Weighting (SAW)")
menu = st.sidebar.radio(
    "Navigasi Menu:",
    ["1. Data Kriteria & Bobot", "2. Data Alternatif (Supplier)", "3. Input Penilaian", "4. Hasil Perhitungan & Ranking"]
)

kriteria_all = run_query("SELECT * FROM tb_kriteria ORDER BY kode_kriteria", fetch=True)
total_bobot = sum(float(k['bobot']) for k in kriteria_all)
st.sidebar.markdown("---")
if round(total_bobot, 2) == 1.00:
    st.sidebar.success(f"Total Bobot Kriteria: {total_bobot:.2f} (Valid)")
else:
    st.sidebar.warning(f"Total Bobot: {total_bobot:.2f} (Sebaiknya 1.00)")

# ==========================================
# MENU 1: CRUD DATA KRITERIA
# ==========================================
if menu == "1. Data Kriteria & Bobot":
    st.header("1. Manajemen Data Kriteria & Bobot")
    
    with st.expander("➕ Tambah Kriteria Baru"):
        with st.form("form_tambah_kriteria"):
            col1, col2, col3, col4 = st.columns(4)
            kode = col1.text_input("Kode (misal: C5)")
            nama = col2.text_input("Nama Kriteria")
            atribut = col3.selectbox("Atribut", ["benefit", "cost"])
            bobot = col4.number_input("Bobot (0.01 - 1.00)", min_value=0.01, max_value=1.00, value=0.10, step=0.05)
            if st.form_submit_button("Simpan Kriteria"):
                if kode and nama:
                    try:
                        run_query(
                            "INSERT INTO tb_kriteria (kode_kriteria, nama_kriteria, atribut, bobot) VALUES (?, ?, ?, ?)",
                            (kode, nama, atribut, bobot)
                        )
                        st.success("Kriteria berhasil ditambahkan!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menyimpan: {e}")

    df_krit = pd.DataFrame(kriteria_all)
    st.dataframe(df_krit, use_container_width=True, hide_index=True)

    if not df_krit.empty:
        st.subheader("Ubah atau Hapus Kriteria")
        pilihan_k = st.selectbox("Pilih Kriteria:", kriteria_all, format_func=lambda x: f"{x['kode_kriteria']} - {x['nama_kriteria']}")
        col_u1, col_u2 = st.columns(2)
        with col_u1:
            with st.form("form_edit_krit"):
                e_nama = st.text_input("Nama Kriteria", value=pilihan_k['nama_kriteria'])
                e_attr = st.selectbox("Atribut", ["benefit", "cost"], index=0 if pilihan_k['atribut'] == 'benefit' else 1)
                e_bobot = st.number_input("Bobot", min_value=0.01, max_value=1.00, value=float(pilihan_k['bobot']), step=0.05)
                if st.form_submit_button("Update Kriteria"):
                    run_query(
                        "UPDATE tb_kriteria SET nama_kriteria=?, atribut=?, bobot=? WHERE id_kriteria=?",
                        (e_nama, e_attr, e_bobot, pilihan_k['id_kriteria'])
                    )
                    st.success("Kriteria diperbarui!")
                    st.rerun()
        with col_u2:
            st.write("Hapus kriteria ini beserta seluruh nilai terkaitnya:")
            if st.button("🗑️ Hapus Kriteria Terpilih", type="primary"):
                run_query("DELETE FROM tb_kriteria WHERE id_kriteria=?", (pilihan_k['id_kriteria'],))
                st.warning("Kriteria dihapus.")
                st.rerun()

# ==========================================
# MENU 2: CRUD DATA ALTERNATIF
# ==========================================
elif menu == "2. Data Alternatif (Supplier)":
    st.header("2. Manajemen Data Alternatif (Supplier)")

    with st.expander("➕ Tambah Supplier Baru"):
        with st.form("form_tambah_alt"):
            c1, c2 = st.columns(2)
            a_kode = c1.text_input("Kode Alternatif (misal: A6)")
            a_nama = c2.text_input("Nama Supplier")
            a_kontak = c1.text_input("No. Telepon / Kontak")
            a_alamat = c2.text_input("Alamat Singkat")
            if st.form_submit_button("Simpan Supplier"):
                if a_kode and a_nama:
                    try:
                        run_query(
                            "INSERT INTO tb_alternatif (kode_alternatif, nama_supplier, kontak, alamat) VALUES (?, ?, ?, ?)",
                            (a_kode, a_nama, a_kontak, a_alamat)
                        )
                        st.success("Supplier berhasil ditambahkan!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menyimpan: {e}")

    alt_all = run_query("SELECT * FROM tb_alternatif ORDER BY kode_alternatif", fetch=True)
    df_alt = pd.DataFrame(alt_all)
    st.dataframe(df_alt, use_container_width=True, hide_index=True)

    if not df_alt.empty:
        st.subheader("Hapus Alternatif")
        pilih_a = st.selectbox("Pilih Supplier:", alt_all, format_func=lambda x: f"{x['kode_alternatif']} - {x['nama_supplier']}")
        if st.button("🗑️ Hapus Supplier Terpilih"):
            run_query("DELETE FROM tb_alternatif WHERE id_alternatif=?", (pilih_a['id_alternatif'],))
            st.warning("Supplier dihapus.")
            st.rerun()

# ==========================================
# MENU 3: INPUT MATRIKS PENILAIAN
# ==========================================
elif menu == "3. Input Penilaian":
    st.header("3. Input Nilai Alternatif per Kriteria")
    alt_all = run_query("SELECT * FROM tb_alternatif ORDER BY kode_alternatif", fetch=True)

    if not alt_all or not kriteria_all:
        st.info("Pastikan data kriteria dan alternatif sudah terisi terlebih dahulu.")
    else:
        pilih_sup = st.selectbox("Pilih Supplier yang Akan Dinilai:", alt_all, format_func=lambda x: f"{x['kode_alternatif']} - {x['nama_supplier']}")
        
        existing = run_query("SELECT id_kriteria, nilai FROM tb_penilaian WHERE id_alternatif=?", (pilih_sup['id_alternatif'],), fetch=True)
        map_nilai = {row['id_kriteria']: float(row['nilai']) for row in existing}

        with st.form("form_nilai"):
            input_values = {}
            for k in kriteria_all:
                default_val = map_nilai.get(k['id_kriteria'], 0.0)
                input_values[k['id_kriteria']] = st.number_input(
                    f"{k['kode_kriteria']} - {k['nama_kriteria']} [{k['atribut'].upper()}]",
                    min_value=0.0, value=default_val, step=1.0
                )
            if st.form_submit_button("💾 Simpan Nilai Penilaian"):
                for id_k, val in input_values.items():
                    run_query(
                        """INSERT INTO tb_penilaian (id_alternatif, id_kriteria, nilai) 
                           VALUES (?, ?, ?) 
                           ON CONFLICT(id_alternatif, id_kriteria) DO UPDATE SET nilai=excluded.nilai""",
                        (pilih_sup['id_alternatif'], id_k, val)
                    )
                st.success(f"Nilai untuk {pilih_sup['nama_supplier']} berhasil disimpan!")

# ==========================================
# MENU 4: PERHITUNGAN SAW & PERANKINGAN
# ==========================================
elif menu == "4. Hasil Perhitungan & Ranking":
    st.header("4. Hasil Perhitungan Metode SAW")

    alt_all = run_query("SELECT * FROM tb_alternatif ORDER BY kode_alternatif", fetch=True)
    nilai_all = run_query("SELECT * FROM tb_penilaian", fetch=True)

    if not alt_all or not kriteria_all or not nilai_all:
        st.warning("Data belum lengkap untuk dihitung.")
    else:
        data_matrix = []
        for a in alt_all:
            row = {"Kode": a['kode_alternatif'], "Nama Supplier": a['nama_supplier']}
            for k in kriteria_all:
                val = next((float(n['nilai']) for n in nilai_all if n['id_alternatif'] == a['id_alternatif'] and n['id_kriteria'] == k['id_kriteria']), 0.0)
                row[k['kode_kriteria']] = val
            data_matrix.append(row)

        df_x = pd.DataFrame(data_matrix)
        st.subheader("A. Matriks Keputusan Awal (X)")
        st.dataframe(df_x, use_container_width=True, hide_index=True)

        df_r = df_x.copy()
        for k in kriteria_all:
            col = k['kode_kriteria']
            if k['atribut'] == 'benefit':
                max_val = df_x[col].max()
                df_r[col] = df_x[col] / max_val if max_val != 0 else 0
            else:
                min_val = df_x[col].min()
                df_r[col] = min_val / df_x[col] if (df_x[col] != 0).all() else 0

        st.subheader("B. Matriks Ternormalisasi (R)")
        st.dataframe(df_r.style.format({k['kode_kriteria']: "{:.4f}" for k in kriteria_all}), use_container_width=True, hide_index=True)

        df_hasil = df_r[["Kode", "Nama Supplier"]].copy()
        skor_v = []
        for idx, row in df_r.iterrows():
            total = sum(row[k['kode_kriteria']] * float(k['bobot']) for k in kriteria_all)
            skor_v.append(round(total, 4))

        df_hasil["Nilai Preferensi (V)"] = skor_v
        df_hasil = df_hasil.sort_values(by="Nilai Preferensi (V)", ascending=False).reset_index(drop=True)
        df_hasil.index += 1
        df_hasil.insert(0, "Peringkat", df_hasil.index)

        st.subheader("C. Hasil Akhir Perankingan")
        terbaik = df_hasil.iloc[0]
        st.success(f"🏆 Rekomendasi Supplier Terbaik: **{terbaik['Nama Supplier']} ({terbaik['Kode']})** dengan nilai preferensi **{terbaik['Nilai Preferensi (V)']:.4f}**.")

        col_res1, col_res2 = st.columns([1.3, 1])
        with col_res1:
            st.dataframe(df_hasil, use_container_width=True, hide_index=True)
        with col_res2:
            st.bar_chart(df_hasil.set_index("Nama Supplier")["Nilai Preferensi (V)"])
