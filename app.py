"""
app.py
Aplikasi Web Analisis Kompleksitas Algoritma Merge Sort (Iteratif vs Rekursif)
Studi Kasus: Pengurutan Data Statistik Pemain FIFA
"""

import html
import inspect
import io
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import mergesort as ms

# =============================================================================
# 1. KONFIGURASI HALAMAN & TEMA
# =============================================================================
st.set_page_config(page_title="MergeSort Lab — Tubes AKA", page_icon="⚽", layout="wide")

BASE_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path(".")
DATA_DIR = BASE_DIR / "data" if (BASE_DIR / "data").exists() else Path("data")
CSS_FILE = BASE_DIR / "style.css" if (BASE_DIR / "style.css").exists() else Path("style.css")

WARNA_ITERATIF = "#1c5b3a"   # hijau rumput
WARNA_REKURSIF = "#e8794b"   # jeruk terakota


def tampilkan_html(kode_html, target=st):
    """Menampilkan potongan HTML (baris kosong & indentasi dibuang agar tidak dianggap kode)."""
    bersih = "\n".join(baris.strip() for baris in kode_html.splitlines() if baris.strip())
    target.markdown(bersih, unsafe_allow_html=True)


def kartu(nama):
    """Membuat wadah berlatar kartu putih (di-styling oleh class .st-key-kartu_* di style.css)."""
    try:
        return st.container(key=f"kartu_{nama}")
    except TypeError:
        return st.container()


if CSS_FILE.exists():
    st.markdown(f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

PILIHAN_DATASET = {
    "FIFA 23": "FIFA23_official_data.csv",
    "FIFA 22 (atribut lengkap)": "FIFA22_official_data.csv",
    "FIFA 21": "FIFA21_official_data.csv",
    "FIFA 20": "FIFA20_official_data.csv",
}

LABEL_STATISTIK = {
    "Overall": "Overall Rating",
    "Potential": "Potential Rating",
    "Special": "Total Skor (Special)",
    "Value_Euro": "Market Value (€)",
    "Wage_Euro": "Gaji Mingguan (€)",
    "Age": "Usia",
    "Finishing": "Finishing",
    "Dribbling": "Dribbling",
    "ShortPassing": "Short Passing",
    "SprintSpeed": "Sprint Speed",
    "ShotPower": "Shot Power",
    "Stamina": "Stamina",
}


# =============================================================================
# 2. MEMBACA & MEMFORMAT DATA PEMAIN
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
    df = pd.read_csv(DATA_DIR / nama_file)
    df["Name"] = df["Name"].astype(str).str.replace("\xa0", " ").str.replace(r"^\d{2}\s+", "", regex=True)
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
    potongan = list(semua_data[:n])
    if skenario == "Terurut (Best Case)":
        potongan, _ = ms.merge_sort_iteratif(potongan, kolom, naik=naik)
    elif skenario == "Terbalik (Worst Case)":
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


def inisial(nama):
    bagian = [b for b in nama.replace(".", " ").split() if b]
    return "".join(b[0] for b in bagian[:2]).upper() or "?"


# =============================================================================
# 3. SIDEBAR — CONTROL PANEL
# =============================================================================
tampilkan_html(
    """
    <div class="brand">
        <div class="brand-logo">⚽</div>
        <div>
            <div class="brand-name">MergeSort Lab</div>
            <div class="brand-sub">Tubes AKA · Kelompok 8</div>
        </div>
    </div>
    <div class="side-label">DATA</div>
    """,
    target=st.sidebar,
)

dataset_ada = {lbl: fn for lbl, fn in PILIHAN_DATASET.items() if (DATA_DIR / fn).exists()}
nama_ds = st.sidebar.selectbox("Dataset FIFA", list(dataset_ada.keys()))
data_pemain, kolom_angka = muat_dataset(dataset_ada[nama_ds])
maks_data = len(data_pemain)

kolom_urut = st.sidebar.selectbox("Statistik yang diurutkan", kolom_angka, format_func=lambda k: LABEL_STATISTIK.get(k, k))
arah = st.sidebar.selectbox("Arah urutan", ["Tertinggi → Terendah", "Terendah → Tertinggi"])
urut_naik = arah.startswith("Terendah")

tampilkan_html('<div class="side-label">ALGORITMA</div>', target=st.sidebar)
metode = st.sidebar.radio("Metode Merge Sort", ["Keduanya (bandingkan)", "Iteratif (Bottom-Up)", "Rekursif (Top-Down)"])
skenario = st.sidebar.selectbox("Kondisi data", ["Acak (Average Case)", "Terurut (Best Case)", "Terbalik (Worst Case)"])

tampilkan_html('<div class="side-label">UKURAN INPUT</div>', target=st.sidebar)
ukuran_n = st.sidebar.number_input(f"Jumlah pemain n (maks {maks_data:,})", min_value=10, max_value=maks_data, value=min(1000, maks_data), step=250)
ulang_k = st.sidebar.slider("Pengulangan rata-rata (K)", min_value=1, max_value=15, value=3)

st.sidebar.write("")
btn_uji = st.sidebar.button("▶  Jalankan Pengujian", type="primary", use_container_width=True)
btn_auto = st.sidebar.button("Uji Otomatis (Multi-n)", use_container_width=True)
btn_reset = st.sidebar.button("Reset Hasil", use_container_width=True)

tampilkan_html(
    """
    <div class="side-promo">
        <b>💡 Tips</b>
        <p>Klik <b>Uji Otomatis</b> untuk menguji n = 100 hingga seluruh data sekaligus, lalu unduh grafiknya untuk laporan.</p>
    </div>
    """,
    target=st.sidebar,
)


# =============================================================================
# 4. MENJALANKAN ALGORITMA & MENYIMPAN RIWAYAT
# =============================================================================
konfig_aktif = (nama_ds, kolom_urut, urut_naik, skenario)
if "riwayat" not in st.session_state or btn_reset or st.session_state.get("konfig_aktif") != konfig_aktif:
    st.session_state.konfig_aktif = konfig_aktif
    st.session_state.riwayat = {}
    st.session_state.hasil_urut = []
    st.session_state.sudah_init = False


def jalankan_uji(n_uji, pilihan_metode, k_loop):
    sampel = siapkan_potongan_data(data_pemain, n_uji, skenario, kolom_urut, urut_naik)
    baris = st.session_state.riwayat.get(n_uji, {"n": n_uji, "iteratif": None, "rekursif": None, "perbandingan": 0})

    if pilihan_metode in ("Keduanya (bandingkan)", "Iteratif (Bottom-Up)"):
        waktu, hasil, cmp = ms.ukur_waktu(ms.merge_sort_iteratif, sampel, kolom_urut, urut_naik, k_loop)
        baris["iteratif"], baris["perbandingan"] = waktu, cmp
        st.session_state.hasil_urut = hasil

    if pilihan_metode in ("Keduanya (bandingkan)", "Rekursif (Top-Down)"):
        waktu, hasil, cmp = ms.ukur_waktu(ms.merge_sort_rekursif, sampel, kolom_urut, urut_naik, k_loop)
        baris["rekursif"], baris["perbandingan"] = waktu, cmp
        st.session_state.hasil_urut = hasil

    st.session_state.riwayat[n_uji] = baris


# Pengujian awal ringan agar halaman langsung berisi grafik
if not st.session_state.sudah_init and not btn_reset:
    for n_awal in [100, 500, 1000, 2500]:
        if n_awal <= maks_data:
            jalankan_uji(n_awal, "Keduanya (bandingkan)", 2)
    st.session_state.sudah_init = True

if btn_uji:
    with st.spinner(f"Mengurutkan {ukuran_n:,} pemain..."):
        jalankan_uji(int(ukuran_n), metode, int(ulang_k))

if btn_auto:
    daftar_n = [n for n in [100, 500, 1000, 2500, 5000, 10000, maks_data] if n <= maks_data]
    progres = st.progress(0, text="Menjalankan pengujian...")
    st.session_state.riwayat = {}
    for i, n_uji in enumerate(daftar_n):
        progres.progress((i + 1) / len(daftar_n), text=f"Menguji n = {n_uji:,}")
        jalankan_uji(n_uji, "Keduanya (bandingkan)", int(ulang_k))
    progres.empty()

riwayat = sorted(st.session_state.riwayat.values(), key=lambda r: r["n"])


# =============================================================================
# 5. HEADER, HERO & KARTU RINGKASAN
# =============================================================================
tampilkan_html(
    f"""
    <div class="page-head">
        <div>
            <h1>Dashboard</h1>
            <p>Bandingkan kecepatan Merge Sort iteratif dan rekursif pada data pemain FIFA.</p>
        </div>
        <div class="head-chip">📂 {html.escape(nama_ds)} · <span>{maks_data:,} pemain</span></div>
    </div>
    <div class="hero-card">
        <div>
            <span class="hero-eyebrow">ANALISIS KOMPLEKSITAS ALGORITMA</span>
            <div class="hero-title">Merge Sort <em>Iteratif</em> vs <em>Rekursif</em><br>untuk statistik pemain sepak bola</div>
            <p class="hero-sub">Kedua algoritma berada di kelas waktu O(n log n). Mari buktikan lewat running time
            pada berbagai ukuran input.</p>
            <div class="hero-tags">
                <span>⏱ Waktu O(n log n)</span>
                <span>🧠 Ruang O(n)</span>
                <span>🎯 {html.escape(LABEL_STATISTIK.get(kolom_urut, kolom_urut))}</span>
            </div>
        </div>
        <div class="hero-ball">⚽</div>
    </div>
    """
)

if riwayat:
    akhir = riwayat[-1]
    t_it = f"{akhir['iteratif']:.2f}<small> ms</small>" if akhir["iteratif"] is not None else "–"
    t_rc = f"{akhir['rekursif']:.2f}<small> ms</small>" if akhir["rekursif"] is not None else "–"
    tampilkan_html(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card feature">
                <div class="kpi-arrow">↗</div>
                <div class="kpi-label">Ukuran Input (n)</div>
                <div class="kpi-value">{akhir['n']:,}</div>
                <div class="kpi-note">{len(riwayat)} ukuran sudah diuji</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-arrow">↗</div>
                <div class="kpi-label">Iteratif · Bottom-Up</div>
                <div class="kpi-value">{t_it}</div>
                <div class="kpi-note">rata-rata {ulang_k}× pengulangan</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-arrow">↗</div>
                <div class="kpi-label">Rekursif · Top-Down</div>
                <div class="kpi-value">{t_rc}</div>
                <div class="kpi-note coral">rata-rata {ulang_k}× pengulangan</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-arrow">↗</div>
                <div class="kpi-label">Perbandingan</div>
                <div class="kpi-value">{akhir['perbandingan']:,}</div>
                <div class="kpi-note">tumbuh mengikuti n log₂ n</div>
            </div>
        </div>
        """
    )

tab1, tab2, tab3 = st.tabs(["📈  Running Time", "🏆  Peringkat Pemain", "📘  Kode & Teori"])


# =============================================================================
# 6. TAB 1 — GRAFIK, RING PERBANDINGAN & TABEL
# =============================================================================
with tab1:
    if not riwayat:
        st.info("Hasil sudah di-reset. Klik **Jalankan Pengujian** atau **Uji Otomatis** di sidebar.")
    else:
        df = pd.DataFrame(riwayat)
        kiri, kanan = st.columns([2.1, 1], gap="medium")

        # --- Grafik garis running time ---
        with kiri:
            with kartu("grafik"):
                tampilkan_html('<p class="card-title">Grafik Running Time</p><p class="card-sub">Rata-rata waktu eksekusi (ms) terhadap ukuran input n</p>')

                fig, ax = plt.subplots(figsize=(7.6, 3.7), dpi=140)
                fig.patch.set_facecolor("white")
                ax.set_facecolor("white")

                df_it = df.dropna(subset=["iteratif"])
                df_rc = df.dropna(subset=["rekursif"])
                if not df_it.empty:
                    ax.plot(df_it["n"], df_it["iteratif"], "-o", color=WARNA_ITERATIF, linewidth=2.6,
                            markersize=7, markerfacecolor="white", markeredgewidth=2, label="Iteratif (Bottom-Up)")
                    ax.fill_between(df_it["n"], df_it["iteratif"], color=WARNA_ITERATIF, alpha=0.07)
                if not df_rc.empty:
                    ax.plot(df_rc["n"], df_rc["rekursif"], "-o", color=WARNA_REKURSIF, linewidth=2.6,
                            markersize=7, markerfacecolor="white", markeredgewidth=2, label="Rekursif (Top-Down)")
                    ax.fill_between(df_rc["n"], df_rc["rekursif"], color=WARNA_REKURSIF, alpha=0.06, hatch="////", edgecolor=WARNA_REKURSIF, linewidth=0)

                ax.set_xlabel("Ukuran input n (pemain)", color="#75807a", fontsize=9)
                ax.set_ylabel("Waktu (ms)", color="#75807a", fontsize=9)
                ax.tick_params(colors="#75807a", labelsize=8.5, length=0)
                ax.grid(axis="y", color="#e9ece7", linewidth=1)
                for sisi in ("top", "right", "left"):
                    ax.spines[sisi].set_visible(False)
                ax.spines["bottom"].set_color("#dfe4dc")
                ax.legend(frameon=False, fontsize=8.5, loc="upper left")
                fig.tight_layout()
                st.pyplot(fig)

                buf = io.BytesIO()
                fig.savefig(buf, format="png", dpi=200, facecolor="white")
                plt.close(fig)
                st.download_button("⬇  Unduh grafik (PNG)", buf.getvalue(), "grafik_running_time.png", "image/png")

        # --- Ring: berapa persen pengujian Iteratif lebih cepat ---
        with kanan:
            with kartu("ring"):
                lengkap = [r for r in riwayat if r["iteratif"] is not None and r["rekursif"] is not None]
                menang_it = sum(1 for r in lengkap if r["iteratif"] <= r["rekursif"])
                persen = round(menang_it / len(lengkap) * 100) if lengkap else 0
                ring_bg = (
                    f"conic-gradient({WARNA_ITERATIF} 0 {persen}%, transparent {persen}% 100%), "
                    f"repeating-linear-gradient(45deg, {WARNA_REKURSIF} 0 3px, #fde3d6 3px 7px)"
                )
                tampilkan_html(
                    f"""
                    <p class="card-title">Siapa Lebih Cepat?</p>
                    <p class="card-sub">Dari {len(lengkap)} pengujian yang menjalankan keduanya</p>
                    <div class="ring-wrap">
                        <div class="ring" style="background: {ring_bg};">
                            <div class="ring-hole ring-center">
                                <b>{persen}%</b>
                                <span>Iteratif unggul</span>
                            </div>
                        </div>
                    </div>
                    <div class="legend">
                        <span><i class="dot dot-iter"></i>Iteratif ({menang_it})</span>
                        <span><i class="dot dot-rec"></i>Rekursif ({len(lengkap) - menang_it})</span>
                    </div>
                    """
                )

        # --- Tabel perbandingan ---
        with kartu("tabel"):
            baris_html = ""
            for r in riwayat:
                it_txt = f"{r['iteratif']:.4f}" if r["iteratif"] is not None else "–"
                rc_txt = f"{r['rekursif']:.4f}" if r["rekursif"] is not None else "–"
                if r["iteratif"] is not None and r["rekursif"] is not None:
                    selisih = abs(r["iteratif"] - r["rekursif"])
                    pemenang = ('<span class="tag tag-iter">Iteratif</span>' if r["iteratif"] <= r["rekursif"]
                                else '<span class="tag tag-rec">Rekursif</span>')
                    selisih_txt = f"{selisih:.4f} ms"
                else:
                    pemenang, selisih_txt = "–", "–"
                baris_html += (f"<tr><td><b>{r['n']:,}</b></td><td>{it_txt}</td><td>{rc_txt}</td>"
                               f"<td>{selisih_txt}</td><td>{r['perbandingan']:,}</td><td>{pemenang}</td></tr>")

            tampilkan_html(
                f"""
                <p class="card-title">Tabel Perbandingan Running Time</p>
                <p class="card-sub">Rata-rata dari K = {ulang_k} kali pengulangan · kondisi data: {html.escape(skenario)}</p>
                <div class="tbl-wrap">
                    <table class="tbl">
                        <thead><tr>
                            <th>INPUT (n)</th><th>ITERATIF (ms)</th><th>REKURSIF (ms)</th>
                            <th>SELISIH</th><th>PERBANDINGAN</th><th>LEBIH CEPAT</th>
                        </tr></thead>
                        <tbody>{baris_html}</tbody>
                    </table>
                </div>
                """
            )
            df_unduh = df.rename(columns={"n": "Input Size (n)", "iteratif": "Iteratif (ms)", "rekursif": "Rekursif (ms)", "perbandingan": "Perbandingan"})
            st.write("")
            st.download_button("⬇  Unduh tabel (CSV)", df_unduh.to_csv(index=False).encode("utf-8"), "tabel_running_time.csv", "text/csv")


# =============================================================================
# 7. TAB 2 — PODIUM & PERINGKAT PEMAIN
# =============================================================================
with tab2:
    hasil = st.session_state.hasil_urut or ms.merge_sort_iteratif(data_pemain[:300], kolom_urut, urut_naik)[0]
    label_kol = LABEL_STATISTIK.get(kolom_urut, kolom_urut)

    if len(hasil) >= 3:
        kartu_podium = ""
        for i in range(3):
            p = hasil[i]
            kartu_podium += f"""
            <div class="pod-card {'first' if i == 0 else ''}">
                <div class="pod-rank rk-{i + 1}">{i + 1}</div>
                <div class="pod-avatar av-{i + 1}">{html.escape(inisial(p['Name']))}</div>
                <div>
                    <div class="pod-name">{html.escape(p['Name'])}</div>
                    <div class="pod-meta">{html.escape(p['Club'])} · {html.escape(p['Posisi'])}</div>
                    <span class="pod-score">{html.escape(label_kol)}: {html.escape(format_angka(p[kolom_urut], kolom_urut))}</span>
                </div>
            </div>"""
        tampilkan_html(f'<div class="podium">{kartu_podium}</div>')

    with kartu("pemain"):
        tampilkan_html(f'<p class="card-title">Daftar Peringkat</p><p class="card-sub">Hasil Merge Sort berdasarkan {html.escape(label_kol)}</p>')
        cari = st.text_input("Cari pemain", placeholder="🔍  Ketik nama pemain, klub, negara, atau posisi...", label_visibility="collapsed")
        if cari:
            q = cari.lower()
            hasil = [p for p in hasil if q in p["Name"].lower() or q in p["Club"].lower()
                     or q in p["Nationality"].lower() or q in p["Posisi"].lower()]

        baris_pemain = ""
        for i, p in enumerate(hasil[:150]):
            baris_pemain += (
                f"<tr><td><b>{i + 1}</b></td>"
                f"<td class='who'><b>{html.escape(p['Name'])}</b><span>{html.escape(p['Nationality'])}</span></td>"
                f"<td>{html.escape(p['Club'])}</td>"
                f"<td><span class='pos {kelas_posisi(p['Posisi'])}'>{html.escape(p['Posisi'])}</span></td>"
                f"<td>{int(p.get('Age', 0))}</td><td>{int(p.get('Overall', 0))}</td>"
                f"<td class='score'>{html.escape(format_angka(p[kolom_urut], kolom_urut))}</td></tr>"
            )
        tampilkan_html(
            f"""
            <div class="tbl-wrap">
                <table class="tbl">
                    <thead><tr>
                        <th>#</th><th>PEMAIN</th><th>KLUB</th><th>POSISI</th><th>USIA</th><th>OVR</th>
                        <th>{html.escape(label_kol.upper())}</th>
                    </tr></thead>
                    <tbody>{baris_pemain}</tbody>
                </table>
            </div>
            """
        )


# =============================================================================
# 8. TAB 3 — KODE SEDERHANA & TEORI KOMPLEKSITAS
# =============================================================================
with tab3:
    tampilkan_html(
        """
        <div class="case-grid">
            <div class="case c-mint"><div class="case-ico">↗</div>
                <div><b>Best Case</b><span>Data sudah terurut · O(n log n)</span></div></div>
            <div class="case c-lilac"><div class="case-ico">≈</div>
                <div><b>Average Case</b><span>Data acak · O(n log n)</span></div></div>
            <div class="case c-peach"><div class="case-ico">↘</div>
                <div><b>Worst Case</b><span>Data terbalik · O(n log n)</span></div></div>
        </div>
        <div class="note">
            <b>Kenapa selalu O(n log n)?</b> Data dibagi dua terus-menerus sehingga ada <b>log₂ n</b> tingkat.
            Di setiap tingkat, fungsi <code>merge()</code> menyentuh semua <b>n</b> elemen satu kali.
            Jadi total kerjanya <b>n × log₂ n</b>, apa pun kondisi datanya. Versi rekursif memakai
            <i>call stack</i> sedalam log₂ n, sedangkan versi iteratif tidak memerlukannya.
        </div>
        """
    )

    kol_it, kol_rc = st.columns(2, gap="medium")
    with kol_it:
        with kartu("kode_it"):
            tampilkan_html('<span class="code-chip chip-iter">1 · Merge Sort Iteratif (Bottom-Up)</span>')
            st.code(inspect.getsource(ms.merge_sort_iteratif), language="python")
    with kol_rc:
        with kartu("kode_rc"):
            tampilkan_html('<span class="code-chip chip-rec">2 · Merge Sort Rekursif (Top-Down)</span>')
            st.code(inspect.getsource(ms.merge_sort_rekursif), language="python")

    with st.expander("Lihat fungsi merge() yang dipakai keduanya"):
        st.code(inspect.getsource(ms.merge), language="python")
