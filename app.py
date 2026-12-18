"""
app.py
Aplikasi Web Analisis Kompleksitas Algoritma Merge Sort (Iteratif vs Rekursif)
Studi Kasus: Pengurutan Data Statistik Pemain FIFA
"""

import inspect
import io
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import mergesort as ms

# 1. KONFIGURASI HALAMAN & MUAT TEMA CSS
st.set_page_config(page_title="Merge Sort FIFA — Tubes AKA", page_icon="⚽", layout="wide")

BASE_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path(".")
CSS_FILE = BASE_DIR / "style.css" if (BASE_DIR / "style.css").exists() else Path("style.css")
if CSS_FILE.exists():
    st.markdown(f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

DATA_DIR = BASE_DIR / "data" if (BASE_DIR / "data").exists() else Path("data")

PILIHAN_DATASET = {
    "FIFA 23 Official Data": "FIFA23_official_data.csv",
    "FIFA 22 Official Data (Atribut Lengkap)": "FIFA22_official_data.csv",
    "FIFA 21 Official Data": "FIFA21_official_data.csv",
    "FIFA 20 Official Data": "FIFA20_official_data.csv",
}

LABEL_STATISTIK = {
    "Overall": "Overall Rating",
    "Potential": "Potential Rating",
    "Special": "Total Skor Statistik (Special)",
    "Value_Euro": "Market Value (€)",
    "Wage_Euro": "Gaji Mingguan (€)",
    "Age": "Usia Pemain",
    "Finishing": "Finishing",
    "Dribbling": "Dribbling",
    "ShortPassing": "Short Passing",
    "SprintSpeed": "Sprint Speed",
    "ShotPower": "Shot Power",
    "Stamina": "Stamina",
}


# 2. FUNGSI SEDERHANA MEMBACA & MEMBERSIHKAN CSV DENGAN PANDAS
def ubah_euro_ke_angka(teks):
    t = str(teks).replace("€", "").replace(",", "").strip().upper()
    if t.endswith("M"):
        return float(t[:-1]) * 1_000_000
    if t.endswith("K"):
        return float(t[:-1]) * 1_000
    try:
        return float(t)
    except ValueError:
        return 0.0


@st.cache_data(show_spinner=False)
def muat_dataset(nama_file):
    df = pd.read_csv(DATA_DIR / nama_file)
    df["Name"] = df["Name"].astype(str).str.replace("\xa0", " ").str.replace(r"^\d{2}\s+", "", regex=True)
    df["Club"] = df["Club"].fillna("Free Agent").astype(str)
    pos_col = "Position" if "Position" in df.columns else "Best Position"
    df["Posisi"] = df[pos_col].fillna("-").astype(str).str.replace(r"<[^>]*>", "", regex=True)
    df["Value_Euro"] = df["Value"].apply(ubah_euro_ke_angka) if "Value" in df.columns else 0.0
    df["Wage_Euro"] = df["Wage"].apply(ubah_euro_ke_angka) if "Wage" in df.columns else 0.0

    kolom_tersedia = [k for k in LABEL_STATISTIK if k in df.columns]
    for kol in kolom_tersedia:
        df[kol] = pd.to_numeric(df[kol], errors="coerce").fillna(0)

    return df.to_dict("records"), kolom_tersedia


def siapkan_potongan_data(semua_data, n, skenario, kolom, naik):
    potongan = list(semua_data[:n])
    if skenario == "Terurut (Best Case)":
        potongan, _ = ms.merge_sort_iteratif(potongan, kolom, naik=naik)
    elif skenario == "Terbalik (Reverse / Worst)":
        potongan, _ = ms.merge_sort_iteratif(potongan, kolom, naik=not naik)
    return potongan


def format_angka(nilai, kolom):
    if kolom in ("Value_Euro", "Wage_Euro"):
        if nilai >= 1_000_000:
            return f"€{nilai / 1_000_000:g}M"
        if nilai >= 1_000:
            return f"€{nilai / 1_000:g}K"
        return f"€{int(nilai)}"
    return str(int(nilai)) if nilai == int(nilai) else f"{nilai:.1f}"


# 3. SIDEBAR: CONTROL PANEL
st.sidebar.markdown("## 🎛️ Control Panel")
st.sidebar.caption("Atur parameter pengujian algoritma Merge Sort di bawah ini.")

dataset_ada = {lbl: fn for lbl, fn in PILIHAN_DATASET.items() if (DATA_DIR / fn).exists()}
nama_ds = st.sidebar.selectbox("📂 Dataset FIFA", list(dataset_ada.keys()))
data_pemain, kolom_angka = muat_dataset(dataset_ada[nama_ds])
maks_data = len(data_pemain)

kolom_urut = st.sidebar.selectbox(
    "📊 Statistik yang Diurutkan",
    kolom_angka,
    format_func=lambda k: LABEL_STATISTIK.get(k, k),
)

metode = st.sidebar.radio(
    "⚡ Pilih Algoritma",
    ["Keduanya (Bandingkan)", "Iteratif (Bottom-Up)", "Rekursif (Top-Down)"],
)

arah = st.sidebar.selectbox("🔃 Arah Urutan", ["Tertinggi → Terendah (Desc)", "Terendah → Tertinggi (Asc)"])
urut_naik = arah.startswith("Terendah")

skenario = st.sidebar.selectbox(
    "🧪 Kondisi Data Masukan",
    ["Data Asli / Acak (Average)", "Terurut (Best Case)", "Terbalik (Reverse / Worst)"],
)

ukuran_n = st.sidebar.number_input(
    f"🔢 Ukuran Input n (Maks: {maks_data:,})",
    min_value=10,
    max_value=maks_data,
    value=min(1000, maks_data),
    step=250,
)

ulang_k = st.sidebar.slider("🔁 Pengulangan Rata-rata (K)", min_value=1, max_value=15, value=3)

btn_uji = st.sidebar.button("▶️ Jalankan Pengujian", type="primary", use_container_width=True)
btn_auto = st.sidebar.button("📈 Uji Otomatis (Multi-Ukuran)", use_container_width=True)
btn_reset = st.sidebar.button("🗑️ Reset Grafik & Tabel", use_container_width=True)


# 4. PENYIMPANAN HASIL & PENGUJIAN OTOMATIS SAAT PARAMETER BERUBAH
konfig_aktif = (nama_ds, kolom_urut, urut_naik, skenario)
if "riwayat" not in st.session_state or btn_reset or st.session_state.get("konfig_aktif") != konfig_aktif:
    st.session_state.konfig_aktif = konfig_aktif
    st.session_state.riwayat = {}
    st.session_state.hasil_urut = []
    st.session_state.udah_init = False


def jalankan_uji(n_uji, pilihan_metode, k_loop):
    sampel = siapkan_potongan_data(data_pemain, n_uji, skenario, kolom_urut, urut_naik)
    baris = st.session_state.riwayat.get(n_uji, {"Input Size (n)": n_uji, "Iteratif (ms)": None, "Rekursif (ms)": None, "Perbandingan": 0})

    if pilihan_metode in ("Keduanya (Bandingkan)", "Iteratif (Bottom-Up)"):
        t_it, hasil, cmp = ms.ukur_waktu(ms.merge_sort_iteratif, sampel, kolom_urut, urut_naik, k_loop)
        baris["Iteratif (ms)"] = round(t_it, 4)
        baris["Perbandingan"] = cmp
        st.session_state.hasil_urut = hasil

    if pilihan_metode in ("Keduanya (Bandingkan)", "Rekursif (Top-Down)"):
        t_rc, hasil, cmp = ms.ukur_waktu(ms.merge_sort_rekursif, sampel, kolom_urut, urut_naik, k_loop)
        baris["Rekursif (ms)"] = round(t_rc, 4)
        baris["Perbandingan"] = cmp
        st.session_state.hasil_urut = hasil

    st.session_state.riwayat[n_uji] = baris


# Isi otomatis benchmark ringan saat pertama dibuka agar grafik langsung tampil bagus
if not st.session_state.udah_init and not btn_reset:
    for n_awal in [100, 500, 1000, 2500]:
        if n_awal <= maks_data:
            jalankan_uji(n_awal, "Keduanya (Bandingkan)", 2)
    st.session_state.udah_init = True

if btn_uji:
    with st.spinner(f"Mengurutkan {ukuran_n:,} pemain FIFA..."):
        jalankan_uji(int(ukuran_n), metode, int(ulang_k))

if btn_auto:
    daftar_n = [n for n in [100, 500, 1000, 2500, 5000, 10000, maks_data] if n <= maks_data]
    progres = st.progress(0, text="Menjalankan pengujian multi-ukuran...")
    st.session_state.riwayat = {}
    for i, n_uji in enumerate(daftar_n):
        progres.progress((i + 1) / len(daftar_n), text=f"Menguji n = {n_uji:,} pemain...")
        jalankan_uji(n_uji, "Keduanya (Bandingkan)", int(ulang_k))
    progres.empty()


# 5. HERO HEADER & KARTU METRIK RINGKASAN
st.markdown(
    f"""
    <div class="hero-card">
        <div class="hero-top">
            <div>
                <h1 class="hero-title">⚽ Analisis Kompleksitas Merge Sort — Statistik Pemain FIFA</h1>
                <p class="hero-sub">Perbandingan Efisiensi Algoritma Iteratif (Bottom-Up) vs Rekursif (Top-Down) pada Data Pemain Sepak Bola</p>
            </div>
        </div>
        <div class="pill-row">
            <span class="pill pill-amber">⚡ Kompleksitas Waktu: O(n log n)</span>
            <span class="pill pill-violet">🧠 Ruang Tambahan: O(n)</span>
            <span class="pill pill-emerald">📂 {nama_ds} ({maks_data:,} Pemain)</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

daftar_riwayat = sorted(st.session_state.riwayat.values(), key=lambda x: x["Input Size (n)"])
if daftar_riwayat:
    terakhir = daftar_riwayat[-1]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Ukuran Data Terbesar (n)", f"{terakhir['Input Size (n)']:,} Pemain")
    m2.metric("Iteratif (Bottom-Up)", f"{terakhir['Iteratif (ms)']:.3f} ms" if terakhir["Iteratif (ms)"] is not None else "-")
    m3.metric("Rekursif (Top-Down)", f"{terakhir['Rekursif (ms)']:.3f} ms" if terakhir["Rekursif (ms)"] is not None else "-")
    m4.metric("Operasi Perbandingan", f"{terakhir['Perbandingan']:,} kali")

st.write("")
tab1, tab2, tab3 = st.tabs(["📊 Grafik & Tabel Running Time", "🏆 Peringkat Pemain FIFA", "💡 Kode Sederhana & Teori"])


# 6. TAB 1: GRAFIK MODERN & TABEL PERBANDINGAN
with tab1:
    if not daftar_riwayat:
        st.info("Data telah di-reset. Klik **▶️ Jalankan Pengujian** atau **📈 Uji Otomatis** di sidebar kiri.")
    else:
        df_tabel = pd.DataFrame(daftar_riwayat)
        df_tabel["Lebih Cepat"] = df_tabel.apply(
            lambda r: "-"
            if pd.isna(r["Iteratif (ms)"]) or pd.isna(r["Rekursif (ms)"])
            else ("Iteratif" if r["Iteratif (ms)"] <= r["Rekursif (ms)"] else "Rekursif"),
            axis=1,
        )

        kiri, kanan = st.columns([1.2, 1], gap="large")

        with kiri:
            fig, ax = plt.subplots(figsize=(7.2, 4.1), dpi=130)
            fig.patch.set_facecolor("#131c2e")
            ax.set_facecolor("#182338")

            df_it = df_tabel.dropna(subset=["Iteratif (ms)"])
            df_rc = df_tabel.dropna(subset=["Rekursif (ms)"])

            if not df_it.empty:
                ax.plot(df_it["Input Size (n)"], df_it["Iteratif (ms)"], "-o", color="#f59e0b", linewidth=2.5, label="Iteratif (Bottom-Up)")
                ax.fill_between(df_it["Input Size (n)"], df_it["Iteratif (ms)"], color="#f59e0b", alpha=0.10)
            if not df_rc.empty:
                ax.plot(df_rc["Input Size (n)"], df_rc["Rekursif (ms)"], "-s", color="#a855f7", linewidth=2.5, label="Rekursif (Top-Down)")
                ax.fill_between(df_rc["Input Size (n)"], df_rc["Rekursif (ms)"], color="#a855f7", alpha=0.10)

            ax.set_title("Grafik Perbandingan Running Time Merge Sort", color="#f8fafc", fontsize=11.5, fontweight="bold", pad=12)
            ax.set_xlabel("Ukuran Input (n Pemain)", color="#cbd5e1", fontsize=9.5)
            ax.set_ylabel("Rata-rata Waktu Eksekusi (ms)", color="#cbd5e1", fontsize=9.5)
            ax.tick_params(colors="#94a3b8", labelsize=8.5)
            ax.grid(True, linestyle="--", alpha=0.22, color="#94a3b8")
            for spine in ("top", "right"):
                ax.spines[spine].set_visible(False)
            for spine in ("bottom", "left"):
                ax.spines[spine].set_color("#334155")
            ax.legend(facecolor="#1e293b", edgecolor="#334155", labelcolor="#f8fafc", fontsize=9)
            fig.tight_layout()
            st.pyplot(fig)

            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=180, facecolor=fig.get_facecolor())
            plt.close(fig)
            st.download_button("📥 Unduh Grafik (PNG)", buf.getvalue(), "grafik_mergesort.png", "image/png")

        with kanan:
            st.markdown("##### 📋 Tabel Perbandingan Waktu Eksekusi")
            st.dataframe(df_tabel, use_container_width=True, hide_index=True, height=315)
            st.download_button(
                "📥 Unduh Tabel (CSV)",
                df_tabel.to_csv(index=False).encode("utf-8"),
                "tabel_mergesort.csv",
                "text/csv",
            )


# 7. TAB 2: KARTU PODIUM TOP-3 & TABEL PERINGKAT PEMAIN FIFA
with tab2:
    hasil_tampil = st.session_state.hasil_urut
    if not hasil_tampil:
        hasil_tampil, _ = ms.merge_sort_iteratif(data_pemain[:300], kolom_urut, urut_naik)

    label_kol = LABEL_STATISTIK.get(kolom_urut, kolom_urut)

    if len(hasil_tampil) >= 3:
        kartu_html = '<div class="podium-grid">'
        medali = ["🥇 Peringkat #1", "🥈 Peringkat #2", "🥉 Peringkat #3"]
        for idx in range(3):
            p = hasil_tampil[idx]
            skor = format_angka(p[kolom_urut], kolom_urut)
            kartu_html += f"""
            <div class="player-card rank-{idx + 1}">
                <div>
                    <div class="p-rank">{medali[idx]}</div>
                    <div class="p-name">{p['Name']}</div>
                    <div class="p-meta">{p['Club']} &bull; {p['Posisi']}</div>
                </div>
                <div class="p-score-box">
                    <div class="p-score-val">{skor}</div>
                    <div class="p-score-lbl">{kolom_urut.replace('_Euro', '')}</div>
                </div>
            </div>"""
        kartu_html += "</div>"
        st.markdown(kartu_html, unsafe_allow_html=True)

    cari = st.text_input("🔍 Cari nama pemain, klub, atau posisi:", "")
    if cari:
        q = cari.lower()
        hasil_tampil = [p for p in hasil_tampil if q in p["Name"].lower() or q in p["Club"].lower() or q in p["Posisi"].lower()]

    df_pemain = pd.DataFrame([
        {
            "Rank": i + 1,
            "Nama Pemain": p["Name"],
            "Klub": p["Club"],
            "Negara": p.get("Nationality", "-"),
            "Posisi": p["Posisi"],
            "Usia": int(p.get("Age", 0)),
            "Overall": int(p.get("Overall", 0)),
            label_kol: format_angka(p[kolom_urut], kolom_urut),
        }
        for i, p in enumerate(hasil_tampil[:500])
    ])
    st.dataframe(df_pemain, use_container_width=True, hide_index=True, height=390)


# 8. TAB 3: TAMPILAN KODE SEDERHANA & PENJELASAN KOMPLEKSITAS
with tab3:
    st.markdown(
        """
        <div class="info-box">
            <strong>Mengapa keduanya berkelas kompleksitas O(n log n)?</strong><br>
            Baik versi <b>Iteratif</b> maupun <b>Rekursif</b> membagi/menggabungkan data sebanyak
            <code>log₂(n)</code> tahapan, dan pada setiap tahap fungsi <code>merge()</code> memeriksa seluruh
            <code>n</code> elemen tepat satu kali. Sehingga total waktu eksekusinya adalah <b>O(n log n)</b>
            pada kondisi terbaik (<i>Best Case</i>), rata-rata (<i>Average Case</i>), maupun terburuk (<i>Worst Case</i>).
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_it, c_rc = st.columns(2)
    with c_it:
        st.markdown("##### 🟠 1. Merge Sort Iteratif (*Bottom-Up*)")
        st.code(inspect.getsource(ms.merge_sort_iteratif), language="python")
    with c_rc:
        st.markdown("##### 🟣 2. Merge Sort Rekursif (*Top-Down*)")
        st.code(inspect.getsource(ms.merge_sort_rekursif), language="python")

    with st.expander("Lihat Kode Fungsi `merge()`"):
        st.code(inspect.getsource(ms.merge), language="python")
