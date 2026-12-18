"""
app.py
Aplikasi Web Streamlit — Analisis Kompleksitas Algoritma Merge Sort
Iteratif (Bottom-Up) vs Rekursif (Top-Down) pada Data Statistik Pemain FIFA.
"""

import csv
import inspect
import io
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import mergesort as ms

# =============================================================================
# KONFIGURASI HALAMAN UTAMA
# =============================================================================
st.set_page_config(
    page_title="Merge Sort FIFA — Tubes AKA",
    page_icon="⚽",
    layout="wide",
)

FOLDER_DATA = Path(__file__).resolve().parent / "data" if "__file__" in globals() else Path("data")
if not FOLDER_DATA.exists():
    FOLDER_DATA = Path("data")

DAFTAR_FILE_FIFA = [
    ("FIFA 23 Official Data", "FIFA23_official_data.csv", "FIFA 23"),
    ("FIFA 22 Official Data (Atribut Lengkap)", "FIFA22_official_data.csv", "FIFA 22"),
    ("FIFA 21 Official Data (Atribut Lengkap)", "FIFA21_official_data.csv", "FIFA 21"),
    ("FIFA 20 Official Data (Atribut Lengkap)", "FIFA20_official_data.csv", "FIFA 20"),
    ("FIFA 19 Official Data", "FIFA19_official_data.csv", "FIFA 19"),
    ("FIFA 18 Official Data", "FIFA18_official_data.csv", "FIFA 18"),
    ("FIFA 17 Official Data", "FIFA17_official_data.csv", "FIFA 17"),
]


# =============================================================================
# FUNGSI CACHE PEMUATAN DATASET AGAR CEPAT
# =============================================================================
@st.cache_data(show_spinner=False)
def muat_dataset_lokal(nama_file, label_edisi):
    jalur = FOLDER_DATA / nama_file
    return ms.baca_file_csv_fifa(jalur, label_edisi)


@st.cache_data(show_spinner=False)
def muat_gabungan_semua_dataset(daftar_tersedia):
    semua_baris = []
    irisan_kolom = None

    for _, nama_file, label_edisi in daftar_tersedia:
        baris, kolom = muat_dataset_lokal(nama_file, label_edisi)
        semua_baris.extend(baris)
        if irisan_kolom is None:
            irisan_kolom = list(kolom)
        else:
            irisan_kolom = [k for k in irisan_kolom if k in kolom]

    return semua_baris, (irisan_kolom or ["Overall"])


def baca_upload_csv(uploaded_file):
    teks = uploaded_file.getvalue().decode("utf-8-sig")
    pembaca = csv.DictReader(io.StringIO(teks))
    header = pembaca.fieldnames or []
    baris = list(pembaca)
    for b in baris:
        b["_edisi"] = uploaded_file.name.replace(".csv", "")
    kolom = [k for k in ms.KOLOM_STATISTIK if k in header]
    return baris, kolom


# =============================================================================
# INISIALISASI SESSION STATE (MENYIMPAN RIWAYAT TABEL & GRAFIK)
# =============================================================================
if "riwayat_uji" not in st.session_state:
    # Menyimpan dictionary hasil dengan key = (ukuran_n, skenario, kolom_statistik)
    st.session_state.riwayat_uji = {}

if "hasil_urut_terakhir" not in st.session_state:
    st.session_state.hasil_urut_terakhir = None

if "info_eksekusi_terakhir" not in st.session_state:
    st.session_state.info_eksekusi_terakhir = None


# =============================================================================
# SIDEBAR: CONTROL PANEL
# =============================================================================
st.sidebar.title("⚙️ Control Panel")

# 1. Cek file CSV yang ada di folder data/
tersedia = [item for item in DAFTAR_FILE_FIFA if (FOLDER_DATA / item[1]).exists()]
opsi_dataset = [item[0] for item in tersedia]
if len(tersedia) > 1:
    opsi_dataset.append(f"Gabungan Semua Dataset ({len(tersedia)} Edisi)")

pilihan_dataset = st.sidebar.selectbox("1. Pilih Dataset FIFA", options=opsi_dataset)
file_upload = st.sidebar.file_uploader("Atau Upload CSV Sendiri (Opsional)", type=["csv"])

if file_upload is not None:
    baris_mentah, kolom_tersedia = baca_upload_csv(file_upload)
    label_dataset_aktif = file_upload.name
elif pilihan_dataset and pilihan_dataset.startswith("Gabungan Semua Dataset"):
    baris_mentah, kolom_tersedia = muat_gabungan_semua_dataset(tersedia)
    label_dataset_aktif = pilihan_dataset
else:
    item_cocok = next(it for it in tersedia if it[0] == pilihan_dataset)
    baris_mentah, kolom_tersedia = muat_dataset_lokal(item_cocok[1], item_cocok[2])
    label_dataset_aktif = item_cocok[0]

total_baris = len(baris_mentah)

# 2. Pilih Statistik Pemain yang Diurutkan
kolom_pilihan = st.sidebar.selectbox(
    "2. Urutkan Berdasarkan Statistik",
    options=kolom_tersedia,
    format_func=lambda k: ms.KOLOM_STATISTIK.get(k, k),
)

# 3. Pilih Algoritma (Memenuhi Syarat Aplikasi #2: Iteratif / Rekursif)
pilihan_metode = st.sidebar.radio(
    "3. Pilih Metode Merge Sort",
    options=[
        "Keduanya (Iteratif vs Rekursif)",
        "Iteratif (Bottom-Up)",
        "Rekursif (Top-Down)",
    ],
)

# 4. Pengaturan Urutan & Skenario Input
arah_urutan = st.sidebar.selectbox(
    "4. Arah Pengurutan",
    options=["Descending (Tertinggi → Terendah)", "Ascending (Terendah → Tertinggi)"],
)
is_ascending = arah_urutan.startswith("Ascending")

skenario_input = st.sidebar.selectbox(
    "5. Skenario Kondisi Data",
    options=[
        "Acak (Average Case)",
        "Terurut (Best Case)",
        "Berselang-seling (Worst Case)",
        "Terbalik (Reverse)",
        "Urutan Asli CSV",
    ],
)

# 5. Ukuran Masukan / Input Size (Memenuhi Syarat Aplikasi #3)
ukuran_n = st.sidebar.number_input(
    f"6. Input Size / Ukuran Data (Maks Dataset: {total_baris:,})",
    min_value=1,
    max_value=max(100_000, total_baris),
    value=min(1000, total_baris),
    step=100,
)

jumlah_k = st.sidebar.number_input(
    "7. K (Jumlah Pengulangan Rata-rata)",
    min_value=1,
    max_value=50,
    value=5,
    step=1,
)

st.sidebar.markdown("---")
tombol_jalankan = st.sidebar.button("▶️ Jalankan Algoritma", type="primary", use_container_width=True)
tombol_auto = st.sidebar.button("📈 Auto Benchmark (Multi-N)", use_container_width=True)
tombol_reset = st.sidebar.button("🗑️ Reset Grafik & Tabel", use_container_width=True)

if tombol_reset:
    st.session_state.riwayat_uji = {}
    st.session_state.hasil_urut_terakhir = None
    st.session_state.info_eksekusi_terakhir = None
    st.rerun()


# =============================================================================
# FUNGSI PEMBANTU MENJALANKAN SATU PENGUJIAN UKURAN N
# =============================================================================
def jalankan_pengujian_satu_n(data_siap, n_uji, metode, skenario, ascending, k_loop, nama_kolom):
    data_uji = ms.siapkan_data_uji(data_siap, n_uji, skenario=skenario, ascending=ascending)
    kunci = (n_uji, skenario, nama_kolom)

    entri = st.session_state.riwayat_uji.get(
        kunci,
        {
            "Input Size (n)": n_uji,
            "Skenario": skenario,
            "Statistik": nama_kolom,
            "Iterative (ms)": None,
            "Recursive (ms)": None,
            "Comparisons Iter": None,
            "Comparisons Rec": None,
        },
    )

    hasil_iter = None
    hasil_rec = None

    if metode in ("Keduanya (Iteratif vs Rekursif)", "Iteratif (Bottom-Up)"):
        waktu_it, hasil_iter, cmp_it = ms.ukur_waktu_ms(
            ms.merge_sort_iterative, data_uji, ascending=ascending, jumlah_loop=k_loop
        )
        entri["Iterative (ms)"] = waktu_it
        entri["Comparisons Iter"] = cmp_it

    if metode in ("Keduanya (Iteratif vs Rekursif)", "Rekursif (Top-Down)"):
        waktu_rc, hasil_rec, cmp_rc = ms.ukur_waktu_ms(
            ms.merge_sort_recursive, data_uji, ascending=ascending, jumlah_loop=k_loop
        )
        entri["Recursive (ms)"] = waktu_rc
        entri["Comparisons Rec"] = cmp_rc

    # Verifikasi apakah hasil Iteratif & Rekursif identik (jika keduanya dijalankan)
    status_valid = "Valid & Terurut"
    if hasil_iter is not None and hasil_rec is not None:
        identik = [p["id_urut_awal"] for p in hasil_iter] == [p["id_urut_awal"] for p in hasil_rec]
        status_valid = "✓ Identik & Stable" if identik else "Berbeda urutan tie-break"

    st.session_state.riwayat_uji[kunci] = entri
    st.session_state.hasil_urut_terakhir = hasil_iter if hasil_iter is not None else hasil_rec
    st.session_state.info_eksekusi_terakhir = {
        "n": n_uji,
        "metode": metode,
        "skenario": skenario,
        "iter_ms": entri["Iterative (ms)"],
        "rec_ms": entri["Recursive (ms)"],
        "cmp": entri["Comparisons Iter"] or entri["Comparisons Rec"] or 0,
        "status": status_valid,
        "kolom": nama_kolom,
    }


# Eksekusi tombol Jalankan Algoritma
if tombol_jalankan:
    with st.spinner(f"Menjalankan {pilihan_metode} untuk n = {ukuran_n:,} (K = {jumlah_k})..."):
        data_siap = ms.bentuk_data_siap_urut(baris_mentah, kolom_pilihan)
        jalankan_pengujian_satu_n(
            data_siap, int(ukuran_n), pilihan_metode, skenario_input, is_ascending, int(jumlah_k), kolom_pilihan
        )

# Eksekusi tombol Auto Benchmark Multi-N
if tombol_auto:
    data_siap = ms.bentuk_data_siap_urut(baris_mentah, kolom_pilihan)
    kandidat_ukuran = [10, 100, 500, 1000, 2500, 5000, 10000, 15000, 25000, 50000]
    daftar_ukuran = [u for u in kandidat_ukuran if u < total_baris] + [total_baris]

    bar_progres = st.progress(0, text="Memulai Auto Benchmark...")
    for idx, n_uji in enumerate(daftar_ukuran):
        bar_progres.progress(
            (idx + 1) / len(daftar_ukuran),
            text=f"Menguji ukuran masukan n = {n_uji:,} ({idx + 1}/{len(daftar_ukuran)})...",
        )
        jalankan_pengujian_satu_n(
            data_siap,
            n_uji,
            "Keduanya (Iteratif vs Rekursif)",
            skenario_input,
            is_ascending,
            int(jumlah_k),
            kolom_pilihan,
        )
    bar_progres.empty()


# =============================================================================
# HEADER HALAMAN UTAMA & RINGKASAN METRIK
# =============================================================================
st.title("⚽ Merge Sort Simulation — FIFA Player Statistics")
st.caption(
    f"**Tugas Besar Analisis Kompleksitas Algoritma (AKA)** • "
    f"Iteratif (*Bottom-Up*) vs Rekursif (*Top-Down*) • "
    f"Kompleksitas Waktu: `O(n log n)` • Dataset Aktif: **{label_dataset_aktif} ({total_baris:,} Pemain)**"
)

if st.session_state.info_eksekusi_terakhir:
    info = st.session_state.info_eksekusi_terakhir
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Input Size Terakhir (n)", f"{info['n']:,} Pemain")
    c2.metric(
        "Waktu Iteratif (Bottom-Up)",
        f"{info['iter_ms']:.4f} ms" if info["iter_ms"] is not None else "-",
    )
    c3.metric(
        "Waktu Rekursif (Top-Down)",
        f"{info['rec_ms']:.4f} ms" if info["rec_ms"] is not None else "-",
    )
    c4.metric("Jumlah Perbandingan", f"{info['cmp']:,}", delta=info["status"])


# =============================================================================
# TIGA TAB UTAMA APLIKASI
# =============================================================================
tab_grafik, tab_pemain, tab_kode = st.tabs([
    "📊 Grafik & Tabel Perbandingan Running Time",
    "🏆 Data Pemain FIFA Terurut",
    "📖 Kode Program & Analisis O(n log n)",
])


# -----------------------------------------------------------------------------
# TAB 1: VISUALISASI GRAFIK & TABEL PERBANDINGAN RUNNING TIME
# -----------------------------------------------------------------------------
with tab_grafik:
    daftar_hasil = sorted(
        st.session_state.riwayat_uji.values(),
        key=lambda x: (x["Input Size (n)"], x["Skenario"]),
    )

    if not daftar_hasil:
        st.info(
            "Belum ada data pengujian. Silakan atur **Input Size (n)** di **Control Panel** (kiri) "
            "lalu klik **▶️ Jalankan Algoritma** atau **📈 Auto Benchmark (Multi-N)**."
        )
    else:
        # Susun DataFrame Tabel Perbandingan
        baris_tabel = []
        for h in daftar_hasil:
            it_ms = h["Iterative (ms)"]
            rc_ms = h["Recursive (ms)"]

            pemenang = "-"
            if it_ms is not None and rc_ms is not None:
                if it_ms < rc_ms:
                    persen = ((rc_ms - it_ms) / rc_ms) * 100 if rc_ms > 0 else 0
                    pemenang = f"Iteratif (+{persen:.1f}%)"
                elif rc_ms < it_ms:
                    persen = ((it_ms - rc_ms) / it_ms) * 100 if it_ms > 0 else 0
                    pemenang = f"Rekursif (+{persen:.1f}%)"
                else:
                    pemenang = "Setara"

            baris_tabel.append({
                "Input Size (n)": h["Input Size (n)"],
                "Skenario": h["Skenario"],
                "Statistik": h["Statistik"],
                "Iterative (ms)": round(it_ms, 4) if it_ms is not None else None,
                "Recursive (ms)": round(rc_ms, 4) if rc_ms is not None else None,
                "Comparisons (Iter)": h["Comparisons Iter"],
                "Comparisons (Rec)": h["Comparisons Rec"],
                "Lebih Cepat": pemenang,
            })

        df_hasil = pd.DataFrame(baris_tabel)

        kol_kiri, kol_kanan = st.columns([1.15, 1])

        with kol_kiri:
            st.subheader("Visualisasi Grafik Running Time")

            # Filter grafik untuk skenario yang sedang dipilih (atau semua bila skenario itu belum ada)
            df_plot = df_hasil[df_hasil["Skenario"] == skenario_input]
            if df_plot.empty:
                df_plot = df_hasil
            df_plot = df_plot.sort_values("Input Size (n)")

            fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=130)
            fig.patch.set_facecolor("#ffffff")
            ax.set_facecolor("#ffffff")

            df_it = df_plot.dropna(subset=["Iterative (ms)"])
            df_rc = df_plot.dropna(subset=["Recursive (ms)"])

            if not df_it.empty:
                ax.plot(
                    df_it["Input Size (n)"],
                    df_it["Iterative (ms)"],
                    marker="o",
                    linewidth=2.3,
                    color="#e6a458",
                    label="Iterative — Bottom-Up (ms)",
                )
            if not df_rc.empty:
                ax.plot(
                    df_rc["Input Size (n)"],
                    df_rc["Recursive (ms)"],
                    marker="s",
                    linewidth=2.3,
                    color="#5e15cc",
                    label="Recursive — Top-Down (ms)",
                )

            ax.set_title(
                f"Perbandingan Running Time Merge Sort (K = {jumlah_k})",
                fontsize=11.5,
                fontweight="bold",
                color="#1f1f1f",
            )
            ax.set_xlabel("Input Size (n Pemain FIFA)", fontsize=10, color="#1f1f1f")
            ax.set_ylabel("Average Execution Time (ms)", fontsize=10, color="#1f1f1f")
            ax.grid(True, linestyle="--", alpha=0.35, color="#888888")
            ax.legend(frameon=True, facecolor="#f8f8f8", edgecolor="#cccccc")
            fig.tight_layout()

            st.pyplot(fig)

            # Tombol unduh gambar PNG untuk laporan Tugas Besar
            buf_png = io.BytesIO()
            fig.savefig(buf_png, format="png", dpi=180)
            plt.close(fig)
            st.download_button(
                label="📥 Unduh Grafik (PNG) untuk Laporan",
                data=buf_png.getvalue(),
                file_name="grafik_running_time_mergesort.png",
                mime="image/png",
            )

        with kol_kanan:
            st.subheader(f"Tabel Perbandingan Running Time (K = {jumlah_k})")
            st.dataframe(df_hasil, use_container_width=True, hide_index=True, height=340)

            csv_bytes = df_hasil.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Unduh Tabel Hasil (CSV)",
                data=csv_bytes,
                file_name="tabel_perbandingan_mergesort.csv",
                mime="text/csv",
            )


# -----------------------------------------------------------------------------
# TAB 2: DATA PEMAIN FIFA HASIL PENGURUTAN
# -----------------------------------------------------------------------------
with tab_pemain:
    st.subheader(f"Peringkat Statistik Pemain FIFA — {ms.KOLOM_STATISTIK.get(kolom_pilihan, kolom_pilihan)}")

    if st.session_state.hasil_urut_terakhir is not None:
        daftar_tampil = st.session_state.hasil_urut_terakhir
    else:
        # Pratinjau awal 200 pemain pertama menggunakan Merge Sort Iteratif
        pratinjau_awal = ms.bentuk_data_siap_urut(baris_mentah[:200], kolom_pilihan)
        daftar_tampil, _ = ms.merge_sort_iterative(pratinjau_awal, ascending=is_ascending)
        st.caption("Menampilkan pratinjau awal 200 pemain. Klik **Jalankan Algoritma** untuk mengurutkan sesuai Input Size (n).")

    kata_cari = st.text_input("🔍 Cari Nama Pemain, Klub, Negara, atau Posisi:", "")

    if kata_cari.strip():
        q = kata_cari.strip().lower()
        daftar_tampil = [
            p for p in daftar_tampil
            if q in p["nama"].lower()
            or q in p["klub"].lower()
            or q in p["negara"].lower()
            or q in p["posisi"].lower()
        ]

    df_pemain = pd.DataFrame([
        {
            "Rank": idx + 1,
            "Nama Pemain": p["nama"],
            "Klub": p["klub"],
            "Negara": p["negara"],
            "Posisi": p["posisi"],
            "Usia": p["usia"],
            "Overall": p["overall"],
            "Edisi": p["edisi"],
            ms.KOLOM_STATISTIK.get(kolom_pilihan, kolom_pilihan): p["tampilan_nilai"],
        }
        for idx, p in enumerate(daftar_tampil[:1000])
    ])

    st.dataframe(df_pemain, use_container_width=True, hide_index=True, height=430)


# -----------------------------------------------------------------------------
# TAB 3: KODE PYTHON & PENJELASAN KOMPLEKSITAS O(n log n)
# -----------------------------------------------------------------------------
with tab_kode:
    st.subheader("Perbandingan Kode Python: Iteratif vs Rekursif")
    st.write(
        "Kedua algoritma menggunakan fungsi `merge()` yang sama persis dan berada pada kelas "
        "kompleksitas waktu asimtotik **O(n log n)** untuk *Best Case*, *Average Case*, maupun *Worst Case*."
    )

    k1, k2 = st.columns(2)
    with k1:
        st.markdown("#### 1. Merge Sort Iteratif (*Bottom-Up*)")
        st.caption("Menggabungkan subarray dari bawah ke atas (`width = 1, 2, 4, 8, ...`) tanpa rekursi.")
        st.code(inspect.getsource(ms.merge_sort_iterative), language="python")

    with k2:
        st.markdown("#### 2. Merge Sort Rekursif (*Top-Down*)")
        st.caption("Membagi array menjadi dua secara rekursif (`T(n) = 2T(n/2) + cn`) lalu menggabungkannya.")
        st.code(inspect.getsource(ms.merge_sort_recursive), language="python")

    with st.expander("Lihat Kode Fungsi `merge()` (Digunakan Bersama)"):
        st.code(inspect.getsource(ms.merge), language="python")
