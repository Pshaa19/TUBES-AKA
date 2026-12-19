"""
app.py
Aplikasi Web Analisis Kompleksitas Algoritma Merge Sort (Iteratif vs Rekursif)
Studi Kasus: Pengurutan Data Statistik Pemain Sepak Bola FIFA
"""

import base64
import html
import importlib
import inspect
import io
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True

SRC_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path("src")
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import mergesort as ms

# =============================================================================
# 1. KONFIGURASI HALAMAN & TEMA SEPAK BOLA 
# =============================================================================
st.set_page_config(page_title="FIFA Matchday Analytics — Merge Sort", page_icon="⚽", layout="wide")

ROOT_DIR = SRC_DIR.parent if SRC_DIR.name == "src" else SRC_DIR
DATA_DIR = ROOT_DIR / "data" if (ROOT_DIR / "data").exists() else Path("data")
CSS_FILE = ROOT_DIR / "web" / "style.css" if (ROOT_DIR / "web" / "style.css").exists() else Path("web/style.css")
SITE_URL_FILE = ROOT_DIR / "site_data_url.txt" if (ROOT_DIR / "site_data_url.txt").exists() else Path("site_data_url.txt")

WARNA_ITERATIF = "#00b865"   # Pitch Emerald Green (Home)
WARNA_REKURSIF = "#ff2882"   # Matchday Magenta Pink (Away)


def tampilkan_html(kode_html, target=st):
    bersih = "\n".join(baris.strip() for baris in kode_html.splitlines() if baris.strip())
    target.markdown(bersih, unsafe_allow_html=True)


def tombol_unduh(label, data_bytes, nama_file, mime):
    b64 = base64.b64encode(data_bytes).decode("ascii")
    tampilkan_html(f'<a class="dl-btn" href="data:{mime};base64,{b64}" download="{html.escape(nama_file)}">{html.escape(label)}</a>')


def kartu(nama):
    try:
        return st.container(key=f"kartu_{nama}")
    except TypeError:
        return st.container()


if CSS_FILE.exists():
    st.markdown(f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

PILIHAN_DATASET = {
    "FIFA 23 Official Data": "FIFA23_official_data.csv",
    "FIFA 22 Official Data": "FIFA22_official_data.csv",
    "FIFA 21 Official Data": "FIFA21_official_data.csv",
    "FIFA 20 Official Data": "FIFA20_official_data.csv",
    "FIFA 19 Official Data": "FIFA19_official_data.csv",
    "FIFA 18 Official Data": "FIFA18_official_data.csv",
    "FIFA 17 Official Data": "FIFA17_official_data.csv",
}

LABEL_STATISTIK = {
    "Overall": "Overall Rating (OVR)",
    "Potential": "Potential Rating (POT)",
    "Special": "Total Skor Statistik (Special)",
    "Value_Euro": "Market Value (€)",
    "Wage_Euro": "Weekly Wage (€)",
    "Age": "Usia Pemain (Age)",
    "Finishing": "Finishing",
    "Dribbling": "Dribbling",
    "ShortPassing": "Short Passing",
    "BallControl": "Ball Control",
    "SprintSpeed": "Sprint Speed",
    "ShotPower": "Shot Power",
    "Stamina": "Stamina",
    "Vision": "Vision",
    "StandingTackle": "Standing Tackle",
    "GKReflexes": "GK Reflexes",
}

# Ilustrasi SVG Lapangan Sepak Bola Taktis
SVG_LAPANGAN = """
<svg viewBox="0 0 240 148" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <rect width="240" height="148" fill="#1c7c44"/>
  <rect x="0" width="30" height="148" fill="#238c4e"/>
  <rect x="60" width="30" height="148" fill="#238c4e"/>
  <rect x="120" width="30" height="148" fill="#238c4e"/>
  <rect x="180" width="30" height="148" fill="#238c4e"/>
  <rect x="8" y="8" width="224" height="132" fill="none" stroke="rgba(255,255,255,0.85)" stroke-width="2"/>
  <line x1="120" y1="8" x2="120" y2="140" stroke="rgba(255,255,255,0.85)" stroke-width="2"/>
  <circle cx="120" cy="74" r="22" fill="none" stroke="rgba(255,255,255,0.85)" stroke-width="2"/>
  <circle cx="120" cy="74" r="2.5" fill="#fff"/>
  <rect x="8" y="40" width="34" height="68" fill="none" stroke="rgba(255,255,255,0.85)" stroke-width="2"/>
  <rect x="198" y="40" width="34" height="68" fill="none" stroke="rgba(255,255,255,0.85)" stroke-width="2"/>
  <polyline points="36,96 86,52 138,84 196,48" fill="none" stroke="#00ff85" stroke-width="2.5" stroke-dasharray="4 3"/>
  <circle cx="36" cy="96" r="5" fill="#00ff85"/>
  <circle cx="86" cy="52" r="5" fill="#00ff85"/>
  <circle cx="138" cy="84" r="5" fill="#ff2882"/>
  <circle cx="196" cy="48" r="6" fill="#facc15" stroke="#fff" stroke-width="1.5"/>
</svg>
"""


# =============================================================================
# 2. FUNGSI PEMBACAAN & FORMAT DATA PEMAIN
# =============================================================================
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
    jalur_lokal = DATA_DIR / nama_file
    if jalur_lokal.exists():
        sumber_csv = jalur_lokal
    else:
        # Mode browser (GitHub Pages / Stlite): ambil CSV dari folder ./data/ sesuai pilihan
        pyodide_http = importlib.import_module("pyodide.http")
        base_url = SITE_URL_FILE.read_text(encoding="utf-8").strip()
        sumber_csv = pyodide_http.open_url(base_url + nama_file)

    df = pd.read_csv(sumber_csv)
    df["Name"] = (
        df["Name"].astype(str)
        .str.replace("\xa0", " ")
        .str.strip()
        .str.replace(r"^\d{2}\s+", "", regex=True)
    )
    df["Club"] = df["Club"].fillna("Free Agent").astype(str)
    df["Nationality"] = df["Nationality"].fillna("-").astype(str)
    kolom_posisi = "Position" if "Position" in df.columns else "Best Position"
    df["Posisi"] = df[kolom_posisi].fillna("-").astype(str).str.replace(r"<[^>]*>", "", regex=True)
    df["Value_Euro"] = df["Value"].apply(ubah_euro_ke_angka) if "Value" in df.columns else 0.0
    df["Wage_Euro"] = df["Wage"].apply(ubah_euro_ke_angka) if "Wage" in df.columns else 0.0

    kolom_tersedia = [k for k in LABEL_STATISTIK if k in df.columns]
    for kol in kolom_tersedia:
        df[kol] = pd.to_numeric(df[kol], errors="coerce").fillna(0)

    return df.to_dict("records"), kolom_tersedia


def siapkan_potongan_data(semua_data, n, skenario, kolom, naik):
    # Acak indeks dengan seed tetap agar sampel ukuran n tidak terpengaruh urutan bawaan CSV
    rng = random.Random(2026 + n)
    indeks = list(range(len(semua_data)))
    rng.shuffle(indeks)
    potongan = [semua_data[i] for i in indeks[:n]]

    if skenario == "Terurut (Best Case)":
        potongan, _ = ms.merge_sort_iteratif(potongan, kolom, naik=naik)
    elif skenario == "Berselang-seling (Worst Case)":
        terurut, _ = ms.merge_sort_iteratif(potongan, kolom, naik=naik)
        potongan = ms.buat_worst_case(terurut)
    elif skenario == "Terurut Terbalik (Reverse)":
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


def kelas_posisi(pos):
    if pos == "GK":
        return "pos-gk"
    if any(k in pos for k in ("ST", "CF", "LW", "RW", "LF", "RF", "LS", "RS")):
        return "pos-att"
    if any(k in pos for k in ("CB", "LB", "RB", "WB")):
        return "pos-def"
    return "pos-mid"


# =============================================================================
# 3. SIDEBAR — TACTICAL CONTROL PANEL
# =============================================================================
tampilkan_html(
    """
    <div class="club-brand">
        <div class="club-crest">FC</div>
        <div>
            <div class="club-title">FIFA Stats Lab</div>
            <div class="club-sub">Merge Sort Analytics · Kel. 8</div>
        </div>
    </div>
    <div class="side-sec">1 · Data Skuad & Atribut</div>
    """,
    target=st.sidebar,
)

mode_browser = SITE_URL_FILE.exists()
dataset_ada = {
    lbl: fn for lbl, fn in PILIHAN_DATASET.items()
    if mode_browser or (DATA_DIR / fn).exists()
}
nama_ds = st.sidebar.selectbox("Edisi Dataset FIFA", list(dataset_ada.keys()))
with st.spinner(f"Memuat {nama_ds}..."):
    data_pemain, kolom_angka = muat_dataset(dataset_ada[nama_ds])
maks_data = len(data_pemain)

kolom_urut = st.sidebar.selectbox("Statistik Pemain", kolom_angka, format_func=lambda k: LABEL_STATISTIK.get(k, k))
arah = st.sidebar.selectbox("Urutan Klasemen", ["Tertinggi → Terendah", "Terendah → Tertinggi"])
urut_naik = arah.startswith("Terendah")

tampilkan_html('<div class="side-sec">2 · Taktik Algoritma</div>', target=st.sidebar)
metode = st.sidebar.radio("Pilih Metode", ["Keduanya (Head-to-Head)", "Iteratif (Bottom-Up)", "Rekursif (Top-Down)"])
skenario = st.sidebar.selectbox(
    "Kondisi Awal Data",
    ["Acak (Average Case)", "Terurut (Best Case)", "Berselang-seling (Worst Case)", "Terurut Terbalik (Reverse)"],
)

tampilkan_html('<div class="side-sec">3 · Ukuran Skuad (Input n)</div>', target=st.sidebar)
ukuran_n = st.sidebar.number_input(f"Jumlah Pemain n (1 s.d. {maks_data:,})", min_value=1, max_value=maks_data, value=min(1000, maks_data), step=100)
ulang_k = st.sidebar.slider("Jumlah Pertandingan Uji (K)", min_value=1, max_value=15, value=3)

st.sidebar.write("")
btn_uji = st.sidebar.button("⚽  Kick-Off Pengujian", type="primary", use_container_width=True)
btn_auto = st.sidebar.button("📊  Full Season Benchmark (Multi-n)", use_container_width=True)
btn_reset = st.sidebar.button("🔄  Reset Papan Skor", use_container_width=True)

tampilkan_html(
    """
    <div class="pitch-mini-card">
        <b>🏟️ Info Lapangan</b>
        <p>Gunakan <b>Full Season Benchmark</b> untuk membandingkan kurva O(n log n) dari 100 hingga ribuan pemain sekaligus.</p>
    </div>
    """,
    target=st.sidebar,
)


# =============================================================================
# 4. EKSEKUSI ALGORITMA & PENYIMPANAN SKOR
# =============================================================================
konfig_aktif = (nama_ds, kolom_urut, urut_naik, skenario)
if "riwayat" not in st.session_state or st.session_state.get("konfig_aktif") != konfig_aktif:
    st.session_state.konfig_aktif = konfig_aktif
    st.session_state.riwayat = {}
    st.session_state.hasil_urut = []
    st.session_state.sudah_init = False

if btn_reset:
    st.session_state.riwayat = {}
    st.session_state.hasil_urut = []
    st.session_state.sudah_init = True


def jalankan_uji(n_uji, pilihan_metode, k_loop):
    sampel = siapkan_potongan_data(data_pemain, n_uji, skenario, kolom_urut, urut_naik)
    baris = st.session_state.riwayat.get(
        n_uji,
        {"n": n_uji, "iteratif": None, "rekursif": None, "cmp_it": None, "cmp_rc": None, "k": k_loop},
    )
    baris["k"] = k_loop

    if pilihan_metode in ("Keduanya (Head-to-Head)", "Iteratif (Bottom-Up)"):
        waktu, hasil, cmp = ms.ukur_waktu(ms.merge_sort_iteratif, sampel, kolom_urut, urut_naik, k_loop)
        baris["iteratif"], baris["cmp_it"] = waktu, cmp
        st.session_state.hasil_urut = hasil

    if pilihan_metode in ("Keduanya (Head-to-Head)", "Rekursif (Top-Down)"):
        waktu, hasil, cmp = ms.ukur_waktu(ms.merge_sort_rekursif, sampel, kolom_urut, urut_naik, k_loop)
        baris["rekursif"], baris["cmp_rc"] = waktu, cmp
        st.session_state.hasil_urut = hasil

    st.session_state.riwayat[n_uji] = baris


if not st.session_state.sudah_init:
    for n_awal in [10, 100, 500, 1000, 2500]:
        if n_awal <= maks_data:
            jalankan_uji(n_awal, "Keduanya (Head-to-Head)", ulang_k)
    st.session_state.sudah_init = True

if btn_uji:
    with st.spinner(f"Mengurutkan {ukuran_n:,} pemain di lapangan..."):
        jalankan_uji(int(ukuran_n), metode, int(ulang_k))

if btn_auto:
    daftar_n = [n for n in [1, 10, 20, 100, 500, 1000, 2500, 5000, 10000, maks_data] if n <= maks_data]
    progres = st.progress(0, text="Memulai Full Season Benchmark...")
    st.session_state.riwayat = {}
    for i, n_uji in enumerate(daftar_n):
        progres.progress((i + 1) / len(daftar_n), text=f"Matchday {i + 1}/{len(daftar_n)} · n = {n_uji:,} pemain")
        jalankan_uji(n_uji, metode, int(ulang_k))
    progres.empty()

riwayat = sorted(st.session_state.riwayat.values(), key=lambda r: r["n"])


# =============================================================================
# 5. MATCHDAY BROADCAST BAR, STADIUM HERO & SCOREBOARD KPI
# =============================================================================
tampilkan_html(
    f"""
    <div class="matchday-bar">
        <div class="md-left">
            <span class="md-live">Matchday Live</span>
            <span>TUGAS BESAR ANALISIS KOMPLEKSITAS ALGORITMA · KELOMPOK 8</span>
        </div>
        <div class="md-right">⚽ {html.escape(nama_ds)} ({maks_data:,} Pemain Resmi)</div>
    </div>
    <div class="stadium-hero">
        <div>
            <span class="hero-kicker">Head-to-Head Algorithm Derby</span>
            <h1 class="hero-title">Merge Sort <span>Iteratif</span> vs <span>Rekursif</span></h1>
            <p class="hero-desc">Mengurutkan peringkat statistik pemain sepak bola FIFA dan membandingkan kecepatan
            eksekusi pendekatan Bottom-Up vs Top-Down pada kelas kompleksitas O(n log n).</p>
            <div class="hero-badges">
                <span class="h-badge">⏱ Kompleksitas: O(n log n)</span>
                <span class="h-badge">🧠 Memori Bantu: O(n)</span>
                <span class="h-badge">🎯 Atribut: {html.escape(LABEL_STATISTIK.get(kolom_urut, kolom_urut))}</span>
            </div>
        </div>
        <div class="pitch-svg-box">{SVG_LAPANGAN}</div>
    </div>
    """
)

if riwayat:
    akhir = riwayat[-1]
    t_it = f"{akhir['iteratif']:.2f}<small> ms</small>" if akhir["iteratif"] is not None else "–"
    t_rc = f"{akhir['rekursif']:.2f}<small> ms</small>" if akhir["rekursif"] is not None else "–"
    if akhir["cmp_it"] is not None and akhir["cmp_rc"] is not None:
        cmp_kpi = f"{akhir['cmp_it']:,} / {akhir['cmp_rc']:,}"
        cmp_foot = "Iteratif / Rekursif · O(n log₂ n)"
    elif akhir["cmp_it"] is not None:
        cmp_kpi = f"{akhir['cmp_it']:,}"
        cmp_foot = "Iteratif · O(n log₂ n)"
    else:
        cmp_kpi = f"{akhir['cmp_rc'] or 0:,}"
        cmp_foot = "Rekursif · O(n log₂ n)"

    tampilkan_html(
        f"""
        <div class="score-grid">
            <div class="score-card sc-main">
                <div class="kpi-lbl">Skuad Diuji (Input n)</div>
                <div class="kpi-val">{akhir['n']:,}</div>
                <div class="kpi-foot">{len(riwayat)} variasi ukuran masukan</div>
            </div>
            <div class="score-card sc-home">
                <div class="kpi-lbl">🟢 Home · Iteratif</div>
                <div class="kpi-val">{t_it}</div>
                <div class="kpi-foot">Bottom-Up Merge Sort</div>
            </div>
            <div class="score-card sc-away">
                <div class="kpi-lbl">🔴 Away · Rekursif</div>
                <div class="kpi-val">{t_rc}</div>
                <div class="kpi-foot">Top-Down Merge Sort</div>
            </div>
            <div class="score-card sc-stat">
                <div class="kpi-lbl">⚡ Duel Perbandingan</div>
                <div class="kpi-val">{cmp_kpi}</div>
                <div class="kpi-foot">{cmp_foot}</div>
            </div>
        </div>
        """
    )

tab1, tab2, tab3 = st.tabs(["📊  Statistik Pertandingan (Running Time)", "🏆  Klasemen & Top Pemain FIFA", "📋  Papan Taktik (Kode & Teori)"])


# =============================================================================
# 6. TAB 1 — GRAFIK RUNNING TIME, HEAD-TO-HEAD BAR & TABEL SKOR
# =============================================================================
with tab1:
    if not riwayat:
        st.info("Papan skor kosong. Klik **⚽ Kick-Off Pengujian** atau **📊 Full Season Benchmark** di panel kiri.")
    else:
        df = pd.DataFrame(riwayat)
        kiri, kanan = st.columns([2.05, 1], gap="medium")

        with kiri:
            with kartu("grafik"):
                tampilkan_html('<p class="sec-title">Grafik Perbandingan Running Time</p><p class="sec-sub">Waktu rata-rata (ms) berdasarkan jumlah pemain n</p>')

                fig, ax = plt.subplots(figsize=(7.5, 3.7), dpi=140)
                fig.patch.set_facecolor("#ffffff")
                ax.set_facecolor("#f9fbfa")

                df_it = df.dropna(subset=["iteratif"])
                df_rc = df.dropna(subset=["rekursif"])
                if not df_it.empty:
                    ax.plot(df_it["n"], df_it["iteratif"], "-o", color=WARNA_ITERATIF, linewidth=2.7,
                            markersize=7, markerfacecolor="#fff", markeredgewidth=2.2, label="Iteratif · Bottom-Up (Home)")
                    ax.fill_between(df_it["n"], df_it["iteratif"], color=WARNA_ITERATIF, alpha=0.10)
                if not df_rc.empty:
                    ax.plot(df_rc["n"], df_rc["rekursif"], "-s", color=WARNA_REKURSIF, linewidth=2.7,
                            markersize=6.5, markerfacecolor="#fff", markeredgewidth=2.2, label="Rekursif · Top-Down (Away)")
                    ax.fill_between(df_rc["n"], df_rc["rekursif"], color=WARNA_REKURSIF, alpha=0.08)

                ax.set_xlabel("Jumlah Pemain FIFA (Input Size n)", color="#37003c", fontsize=9, fontweight="bold")
                ax.set_ylabel("Waktu Eksekusi (ms)", color="#37003c", fontsize=9, fontweight="bold")
                ax.tick_params(colors="#6b7280", labelsize=8.5)
                ax.grid(axis="y", color="#e5e7eb", linestyle="--", linewidth=0.9)
                for sisi in ("top", "right"):
                    ax.spines[sisi].set_visible(False)
                for sisi in ("bottom", "left"):
                    ax.spines[sisi].set_color("#d1d5db")
                ax.legend(frameon=True, facecolor="#ffffff", edgecolor="#e5e7eb", fontsize=8.5, loc="upper left")
                fig.tight_layout()
                st.pyplot(fig)

                buf = io.BytesIO()
                fig.savefig(buf, format="png", dpi=200, facecolor="#ffffff")
                plt.close(fig)
                tombol_unduh("⬇  Unduh Grafik Pertandingan (PNG)", buf.getvalue(), "grafik_mergesort_fifa.png", "image/png")

        with kanan:
            with kartu("h2h"):
                lengkap = [r for r in riwayat if r["iteratif"] is not None and r["rekursif"] is not None]
                if not lengkap:
                    tampilkan_html(
                        """
                        <p class="sec-title">Head-to-Head</p>
                        <p class="sec-sub">Menunggu hasil kedua algoritma</p>
                        <div class="match-fact">
                            Jalankan <b>Iteratif</b> dan <b>Rekursif</b> pada ukuran <b>n</b> yang sama (atau pilih <b>Keduanya</b>) untuk melihat skor perbandingan kecepatan Head-to-Head.
                        </div>
                        """
                    )
                else:
                    menang_it = sum(1 for r in lengkap if r["iteratif"] <= r["rekursif"])
                    menang_rc = len(lengkap) - menang_it
                    p_it = round(menang_it / len(lengkap) * 100)
                    p_rc = 100 - p_it

                    if menang_rc > menang_it:
                        analisis_taktis = (
                            "Rekursif (Top-Down) unggul pada data uji ini karena pembagian subarray tengah "
                            "lebih seimbang saat ukuran n bukan pangkat 2, sehingga menghasilkan lebih sedikit perbandingan "
                            "(meski memakai <i>call stack</i> O(log n))."
                        )
                    elif menang_it > menang_rc:
                        analisis_taktis = (
                            "Iteratif (Bottom-Up) unggul pada data uji ini karena tidak memiliki beban pemanggilan "
                            "<i>call stack</i> rekursif (stack space O(1))."
                        )
                    else:
                        analisis_taktis = (
                            "Performa keduanya seimbang pada ukuran uji ini; keduanya sama-sama berada di kelas "
                            "kompleksitas waktu Θ(n log n)."
                        )

                    tampilkan_html(
                        f"""
                        <p class="sec-title">Head-to-Head</p>
                        <p class="sec-sub">Dominasi kecepatan dari {len(lengkap)} ukuran uji</p>
                        <div class="h2h-teams">
                            <div class="h2h-side h2h-home">
                                <b>Iteratif</b>
                                <div class="h2h-big">{p_it}%</div>
                            </div>
                            <div class="h2h-side h2h-away">
                                <b>Rekursif</b>
                                <div class="h2h-big">{p_rc}%</div>
                            </div>
                        </div>
                        <div class="h2h-bar">
                            <div class="h2h-fill-home" style="width:{p_it}%"></div>
                            <div class="h2h-fill-away" style="width:{p_rc}%"></div>
                        </div>
                        <div class="match-fact">
                            <b>Skor Kemenangan:</b> Iteratif unggul di <b>{menang_it}</b> ukuran uji, Rekursif unggul di <b>{menang_rc}</b> ukuran uji.
                        </div>
                        <div class="match-fact">
                            <b>Analisis Taktis:</b> {analisis_taktis}
                        </div>
                        """
                    )

        with kartu("tabel"):
            baris_html = ""
            for r in riwayat:
                it_txt = f"{r['iteratif']:.4f}" if r["iteratif"] is not None else "–"
                rc_txt = f"{r['rekursif']:.4f}" if r["rekursif"] is not None else "–"
                if r["iteratif"] is not None and r["rekursif"] is not None:
                    selisih = f"{abs(r['iteratif'] - r['rekursif']):.4f} ms"
                    unggul = ('<span class="tag tag-iter">Iteratif</span>' if r["iteratif"] <= r["rekursif"]
                              else '<span class="tag tag-rec">Rekursif</span>')
                else:
                    selisih, unggul = "–", "–"
                if r["cmp_it"] is not None and r["cmp_rc"] is not None:
                    cmp_txt = f"{r['cmp_it']:,} / {r['cmp_rc']:,}"
                elif r["cmp_it"] is not None:
                    cmp_txt = f"{r['cmp_it']:,}"
                else:
                    cmp_txt = f"{r['cmp_rc'] or 0:,}"
                baris_html += (f"<tr><td><b>{r['n']:,} Pemain</b></td><td>{it_txt}</td><td>{rc_txt}</td>"
                               f"<td>{selisih}</td><td>{cmp_txt}</td><td>{unggul}</td></tr>")

            k_unik = sorted({r.get("k", ulang_k) for r in riwayat})
            info_k = f"K = {k_unik[0]}" if len(k_unik) == 1 else f"K = {', '.join(map(str, k_unik))}"

            tampilkan_html(
                f"""
                <p class="sec-title">Tabel Hasil Pertandingan Running Time</p>
                <p class="sec-sub">Rata-rata dari {info_k} kali percobaan · Kondisi: {html.escape(skenario)}</p>
                <div class="tbl-wrap">
                    <table class="tbl">
                        <thead><tr>
                            <th>UKURAN SKUAD (n)</th><th>ITERATIF (ms)</th><th>REKURSIF (ms)</th>
                            <th>SELISIH WAKTU</th><th>PERBANDINGAN (IT / REK)</th><th>PEMENANG</th>
                        </tr></thead>
                        <tbody>{baris_html}</tbody>
                    </table>
                </div>
                """
            )
            df_csv = df.rename(columns={"n": "Input Size (n)", "iteratif": "Iteratif (ms)", "rekursif": "Rekursif (ms)", "perbandingan": "Perbandingan"})
            st.write("")
            tombol_unduh("⬇  Unduh Tabel Skor (CSV)", df_csv.to_csv(index=False).encode("utf-8"), "tabel_mergesort_fifa.csv", "text/csv")


# =============================================================================
# 7. TAB 2 — KARTU TOP-3 ALA EA FC / FUT & KLASEMEN PEMAIN
# =============================================================================
with tab2:
    hasil = st.session_state.hasil_urut or ms.merge_sort_iteratif(data_pemain[:300], kolom_urut, urut_naik)[0]
    label_kol = LABEL_STATISTIK.get(kolom_urut, kolom_urut)

    if len(hasil) >= 3:
        kartu_fut = ""
        for i in range(3):
            p = hasil[i]
            kartu_fut += f"""
            <div class="fut-card {'gold' if i == 0 else ''}">
                <div class="fut-rank">#{i + 1}</div>
                <div class="fut-badge">
                    <span class="fut-ovr">{int(p.get('Overall', 0))}</span>
                    <span class="fut-pos">{html.escape(p['Posisi'])}</span>
                </div>
                <div>
                    <div class="fut-name">{html.escape(p['Name'])}</div>
                    <div class="fut-club">{html.escape(p['Club'])} · {html.escape(p['Nationality'])}</div>
                    <span class="fut-stat">{html.escape(label_kol)}: {html.escape(format_angka(p[kolom_urut], kolom_urut))}</span>
                </div>
            </div>"""
        tampilkan_html(f'<div class="fut-grid">{kartu_fut}</div>')

    with kartu("klasemen"):
        tampilkan_html(f'<p class="sec-title">Klasemen Statistik Pemain</p><p class="sec-sub">Diurutkan dengan Merge Sort berdasarkan {html.escape(label_kol)} (4 teratas ditandai zona hijau)</p>')
        cari = st.text_input("Cari pemain", placeholder="🔍  Cari nama pemain, klub, negara, atau posisi (contoh: Messi, Real Madrid, ST)...", label_visibility="collapsed")
        if cari:
            q = cari.lower()
            hasil = [p for p in hasil if q in p["Name"].lower() or q in p["Club"].lower()
                     or q in p["Nationality"].lower() or q in p["Posisi"].lower()]

        baris_pemain = ""
        if not hasil:
            baris_pemain = (
                "<tr><td colspan='7' style='text-align:center;padding:18px;color:#6b7280;'>"
                "Pemain tidak ditemukan pada sampel ukuran <b>n</b> saat ini. Coba kata kunci lain atau naikkan Jumlah Pemain n."
                "</td></tr>"
            )
        for i, p in enumerate(hasil[:150]):
            zona = "class='ucl-spot'" if i < 4 else ""
            baris_pemain += (
                f"<tr {zona}><td><b>{i + 1}</b></td>"
                f"<td class='who'><b>{html.escape(p['Name'])}</b><span>{html.escape(p['Nationality'])}</span></td>"
                f"<td>{html.escape(p['Club'])}</td>"
                f"<td><span class='pos {kelas_posisi(p['Posisi'])}'>{html.escape(p['Posisi'])}</span></td>"
                f"<td>{int(p.get('Age', 0))}</td><td><b>{int(p.get('Overall', 0))}</b></td>"
                f"<td class='score-hi'>{html.escape(format_angka(p[kolom_urut], kolom_urut))}</td></tr>"
            )
        tampilkan_html(
            f"""
            <div class="tbl-wrap">
                <table class="tbl">
                    <thead><tr>
                        <th>POS</th><th>PEMAIN</th><th>KLUB</th><th>PERAN</th><th>USIA</th><th>OVR</th>
                        <th>{html.escape(label_kol.upper())}</th>
                    </tr></thead>
                    <tbody>{baris_pemain}</tbody>
                </table>
            </div>
            """
        )


# =============================================================================
# 8. TAB 3 — PAPAN TAKTIK: KODE SEDERHANA & TEORI O(n log n)
# =============================================================================
with tab3:
    tampilkan_html(
        """
        <div class="tactic-grid">
            <div class="tactic-card tc-best">
                <b>🟢 Best Case · O(n log n)</b>
                <span>Data sudah terurut (~½ n log₂ n perbandingan)</span>
            </div>
            <div class="tactic-card tc-avg">
                <b>🔵 Average Case · O(n log n)</b>
                <span>Data pemain acak (~n log₂ n perbandingan)</span>
            </div>
            <div class="tactic-card tc-worst">
                <b>🔴 Worst Case · O(n log n)</b>
                <span>Urutan terbalik / berselang-seling</span>
            </div>
        </div>
        <div class="tactic-note">
            <b>📋 Catatan Taktik Kompleksitas:</b> Baik <b>Merge Sort Iteratif</b> maupun <b>Rekursif</b> membagi dan
            menggabungkan daftar pemain sebanyak <b>log₂(n)</b> babak. Di setiap babak, fungsi <code>merge()</code>
            memproses seluruh <b>n</b> pemain satu kali, sehingga total waktunya selalu konsisten di kelas <b>O(n log n)</b>.
        </div>
        """
    )

    kol_it, kol_rc = st.columns(2, gap="medium")
    with kol_it:
        with kartu("kode_it"):
            tampilkan_html('<span class="team-chip team-home">🟢 Home · Merge Sort Iteratif (Bottom-Up)</span>')
            st.code(inspect.getsource(ms.merge_sort_iteratif), language="python")
    with kol_rc:
        with kartu("kode_rc"):
            tampilkan_html('<span class="team-chip team-away">🔴 Away · Merge Sort Rekursif (Top-Down)</span>')
            st.code(inspect.getsource(ms.merge_sort_rekursif), language="python")

    with st.expander("Lihat Kode Fungsi merge() (Wasit Penggabung Subarray)"):
        st.code(inspect.getsource(ms.merge), language="python")
