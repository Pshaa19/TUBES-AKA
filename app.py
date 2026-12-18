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

# 1. KONFIGURASI HALAMAN & MUAT TEMA CSS BERWARNA
st.set_page_config(page_title="Merge Sort FIFA — Tubes AKA", page_icon="⚽", layout="wide")

BASE_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path(".")
CSS_FILE = BASE_DIR / "style.css" if (BASE_DIR / "style.css").exists() else Path("style.css")
if CSS_FILE.exists():
    st.markdown(f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

DATA_DIR = BASE_DIR / "data" if (BASE_DIR / "data").exists() else Path("data")


def tampilkan_html(kode_html, target=st):
    bersih = "\n".join(baris.strip() for baris in kode_html.splitlines() if baris.strip())
    target.markdown(bersih, unsafe_allow_html=True)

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


# 2. FUNGSI SEDERHANA MEMBACA & MEMFORMAT DATA PEMAIN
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


def warna_posisi(pos):
    if pos == "GK":
        return "pos-gk"
    if any(k in pos for k in ("ST", "CF", "LW", "RW", "LF", "RF", "LS", "RS")):
        return "pos-att"
    if any(k in pos for k in ("CB", "LB", "RB", "WB")):
        return "pos-def"
    return "pos-mid"


# 3. SIDEBAR: CONTROL PANEL BERWARNA
tampilkan_html(
    """
    <div class="sidebar-banner">
        <h2>🎛️ Control Panel</h2>
        <p>Atur ukuran input & jalankan simulasi Merge Sort</p>
    </div>
    """,
    target=st.sidebar,
)

dataset_ada = {lbl: fn for lbl, fn in PILIHAN_DATASET.items() if (DATA_DIR / fn).exists()}
nama_ds = st.sidebar.selectbox("📂 Dataset FIFA", list(dataset_ada.keys()))
data_pemain, kolom_angka = muat_dataset(dataset_ada[nama_ds])
maks_data = len(data_pemain)

kolom_urut = st.sidebar.selectbox("🎯 Statistik Pemain", kolom_angka, format_func=lambda k: LABEL_STATISTIK.get(k, k))
metode = st.sidebar.radio("⚡ Pilih Algoritma", ["Keduanya (Bandingkan)", "Iteratif (Bottom-Up)", "Rekursif (Top-Down)"])
arah = st.sidebar.selectbox("🔃 Arah Urutan", ["Tertinggi → Terendah (Desc)", "Terendah → Tertinggi (Asc)"])
urut_naik = arah.startswith("Terendah")
skenario = st.sidebar.selectbox("🧪 Kondisi Data", ["Data Asli / Acak (Average)", "Terurut (Best Case)", "Terbalik (Reverse / Worst)"])
ukuran_n = st.sidebar.number_input(f"🔢 Ukuran Input n (Maks: {maks_data:,})", min_value=10, max_value=maks_data, value=min(1000, maks_data), step=250)
ulang_k = st.sidebar.slider("🔁 Pengulangan Rata-rata (K)", min_value=1, max_value=15, value=3)

btn_uji = st.sidebar.button("▶️ Jalankan Pengujian", type="primary", use_container_width=True)
btn_auto = st.sidebar.button("📈 Uji Otomatis (Multi-Ukuran)", use_container_width=True)
btn_reset = st.sidebar.button("🗑️ Reset Grafik & Tabel", use_container_width=True)


# 4. EKSEKUSI ALGORITMA & SIMPAN RIWAYAT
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


# 5. HERO HEADER & 4 KARTU KPI BERWARNA-WARNI
tampilkan_html(
    f"""
    <div class="hero-card">
        <h1 class="hero-title">⚽ Analisis Kompleksitas <span class="hero-highlight">Merge Sort</span> — Statistik FIFA</h1>
        <p class="hero-sub">Perbandingan Running Time Algoritma Iteratif (Bottom-Up) vs Rekursif (Top-Down) pada Data Pemain Sepak Bola</p>
        <div class="pill-row">
            <span class="pill pill-orange">⚡ Kompleksitas Waktu: O(n log n)</span>
            <span class="pill pill-purple">🧠 Kompleksitas Ruang: O(n)</span>
            <span class="pill pill-cyan">📂 {html.escape(nama_ds)} ({maks_data:,} Pemain)</span>
        </div>
    </div>
    """
)

daftar_riwayat = sorted(st.session_state.riwayat.values(), key=lambda x: x["Input Size (n)"])
if daftar_riwayat:
    last = daftar_riwayat[-1]
    it_str = f"{last['Iteratif (ms)']:.3f} ms" if last["Iteratif (ms)"] is not None else "-"
    rc_str = f"{last['Rekursif (ms)']:.3f} ms" if last["Rekursif (ms)"] is not None else "-"
    tampilkan_html(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card kpi-cyan">
                <div class="kpi-label">🔢 Ukuran Masukan (n)</div>
                <div class="kpi-value">{last['Input Size (n)']:,}</div>
                <div class="kpi-sub">Data pemain FIFA diuji</div>
            </div>
            <div class="kpi-card kpi-orange">
                <div class="kpi-label">🟠 Merge Sort Iteratif</div>
                <div class="kpi-value">{it_str}</div>
                <div class="kpi-sub">Pendekatan Bottom-Up</div>
            </div>
            <div class="kpi-card kpi-purple">
                <div class="kpi-label">🟣 Merge Sort Rekursif</div>
                <div class="kpi-value">{rc_str}</div>
                <div class="kpi-sub">Pendekatan Top-Down</div>
            </div>
            <div class="kpi-card kpi-emerald">
                <div class="kpi-label">🟢 Jumlah Perbandingan</div>
                <div class="kpi-value">{last['Perbandingan']:,}</div>
                <div class="kpi-sub">Sesuai pertumbuhan n log₂ n</div>
            </div>
        </div>
        """
    )

tab1, tab2, tab3 = st.tabs(["📊 Grafik & Tabel Running Time", "🏆 Peringkat Pemain FIFA", "💡 Kode Sederhana & Teori"])


# 6. TAB 1: GRAFIK BERWARNA CERAH & TABEL PERBANDINGAN BERWARNA
with tab1:
    if not daftar_riwayat:
        st.info("Data telah di-reset. Klik **▶️ Jalankan Pengujian** atau **📈 Uji Otomatis** di Control Panel kiri.")
    else:
        df_tabel = pd.DataFrame(daftar_riwayat)
        kiri, kanan = st.columns([1.18, 1], gap="large")

        with kiri:
            fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=135)
            fig.patch.set_facecolor("#151a3a")
            ax.set_facecolor("#1b224a")

            df_it = df_tabel.dropna(subset=["Iteratif (ms)"])
            df_rc = df_tabel.dropna(subset=["Rekursif (ms)"])

            if not df_it.empty:
                ax.plot(df_it["Input Size (n)"], df_it["Iteratif (ms)"], "-o", color="#fb923c", markersize=7, markeredgecolor="#fff", markeredgewidth=1.2, linewidth=2.6, label="Iteratif (Bottom-Up)")
                ax.fill_between(df_it["Input Size (n)"], df_it["Iteratif (ms)"], color="#fb923c", alpha=0.14)
            if not df_rc.empty:
                ax.plot(df_rc["Input Size (n)"], df_rc["Rekursif (ms)"], "-D", color="#e879f9", markersize=6.5, markeredgecolor="#fff", markeredgewidth=1.2, linewidth=2.6, label="Rekursif (Top-Down)")
                ax.fill_between(df_rc["Input Size (n)"], df_rc["Rekursif (ms)"], color="#e879f9", alpha=0.15)

            ax.set_title("Perbandingan Running Time: Iteratif vs Rekursif", color="#ffffff", fontsize=11.5, fontweight="bold", pad=12)
            ax.set_xlabel("Ukuran Input (n Pemain FIFA)", color="#dbeafe", fontsize=9.5)
            ax.set_ylabel("Rata-rata Waktu Eksekusi (ms)", color="#dbeafe", fontsize=9.5)
            ax.tick_params(colors="#cbd5e1", labelsize=8.5)
            ax.grid(True, linestyle="--", alpha=0.22, color="#818cf8")
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            for sp in ("bottom", "left"):
                ax.spines[sp].set_color("#4f46e5")
            ax.legend(facecolor="#232a5c", edgecolor="#6366f1", labelcolor="#ffffff", fontsize=9)
            fig.tight_layout()
            st.pyplot(fig)

            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=180, facecolor=fig.get_facecolor())
            plt.close(fig)
            st.download_button("📥 Unduh Grafik (PNG)", buf.getvalue(), "grafik_mergesort.png", "image/png")

        with kanan:
            baris_html = ""
            for r in daftar_riwayat:
                it_v, rc_v = r["Iteratif (ms)"], r["Rekursif (ms)"]
                it_txt = f"{it_v:.4f}" if it_v is not None else "-"
                rc_txt = f"{rc_v:.4f}" if rc_v is not None else "-"
                if it_v is not None and rc_v is not None:
                    unggul = '<span class="badge-iter">🟠 Iteratif</span>' if it_v <= rc_v else '<span class="badge-rec">🟣 Rekursif</span>'
                else:
                    unggul = "-"
                baris_html += f"<tr><td><b>{r['Input Size (n)']:,}</b></td><td>{it_txt}</td><td>{rc_txt}</td><td>{r['Perbandingan']:,}</td><td>{unggul}</td></tr>"

            tampilkan_html(
                f"""
                <div class="color-table-wrap">
                    <div class="color-table-scroll">
                        <table class="color-table">
                            <thead>
                                <tr>
                                    <th>Input (n)</th>
                                    <th>Iteratif (ms)</th>
                                    <th>Rekursif (ms)</th>
                                    <th>Perbandingan</th>
                                    <th>Lebih Cepat</th>
                                </tr>
                            </thead>
                            <tbody>{baris_html}</tbody>
                        </table>
                    </div>
                </div>
                """
            )
            st.download_button("📥 Unduh Tabel (CSV)", df_tabel.to_csv(index=False).encode("utf-8"), "tabel_mergesort.csv", "text/csv")


# 7. TAB 2: KARTU PODIUM BERWARNA & DAFTAR PERINGKAT PEMAIN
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
                    <div class="p-name">{html.escape(p['Name'])}</div>
                    <div class="p-meta">{html.escape(p['Club'])} &bull; {html.escape(p['Posisi'])}</div>
                </div>
                <div class="p-score-box">
                    <div class="p-score-val">{html.escape(skor)}</div>
                    <div class="p-score-lbl">{html.escape(kolom_urut.replace('_Euro', ''))}</div>
                </div>
            </div>"""
        kartu_html += "</div>"
        tampilkan_html(kartu_html)

    cari = st.text_input("🔍 Cari nama pemain, klub, negara, atau posisi:", "")
    if cari:
        q = cari.lower()
        hasil_tampil = [p for p in hasil_tampil if q in p["Name"].lower() or q in p["Club"].lower() or q in p["Nationality"].lower() or q in p["Posisi"].lower()]

    baris_pemain = ""
    for i, p in enumerate(hasil_tampil[:150]):
        pos_cls = warna_posisi(p["Posisi"])
        skor_str = format_angka(p[kolom_urut], kolom_urut)
        baris_pemain += (
            f"<tr>"
            f"<td><b>#{i + 1}</b></td>"
            f"<td><b>{html.escape(p['Name'])}</b><br><span style='font-size:0.75rem;color:#94a3b8'>{html.escape(p['Nationality'])}</span></td>"
            f"<td>{html.escape(p['Club'])}</td>"
            f"<td><span class='pos-pill {pos_cls}'>{html.escape(p['Posisi'])}</span></td>"
            f"<td>{int(p.get('Age', 0))}</td>"
            f"<td><b>{int(p.get('Overall', 0))}</b></td>"
            f"<td style='color:#fde047;font-weight:800'>{html.escape(skor_str)}</td>"
            f"</tr>"
        )

    tampilkan_html(
        f"""
        <div class="color-table-wrap">
            <div class="color-table-scroll">
                <table class="color-table">
                    <thead>
                        <tr>
                            <th>Rank</th>
                            <th>Pemain</th>
                            <th>Klub</th>
                            <th>Posisi</th>
                            <th>Usia</th>
                            <th>OVR</th>
                            <th>{html.escape(label_kol)}</th>
                        </tr>
                    </thead>
                    <tbody>{baris_pemain}</tbody>
                </table>
            </div>
        </div>
        """
    )


# 8. TAB 3: TAMPILAN KODE SEDERHANA & PENJELASAN KOMPLEKSITAS
with tab3:
    tampilkan_html(
        """
        <div class="info-box">
            <strong>✨ Mengapa Kedua Algoritma Memiliki Kompleksitas Waktu O(n log n)?</strong><br>
            Baik versi <b>Iteratif (Bottom-Up)</b> maupun <b>Rekursif (Top-Down)</b> menyelesaikan pengurutan dalam
            <code>log₂(n)</code> tahapan penggabungan. Pada setiap tahap, fungsi <code>merge()</code> menyatukan
            <code>n</code> elemen secara berurutan. Oleh karena itu, keduanya selalu berada di kelas kompleksitas
            <b>O(n log n)</b> baik untuk skenario terbaik, rata-rata, maupun terburuk.
        </div>
        """
    )

    c_it, c_rc = st.columns(2)
    with c_it:
        st.markdown('<div class="code-header-iter">🟠 1. Merge Sort Iteratif (Bottom-Up)</div>', unsafe_allow_html=True)
        st.code(inspect.getsource(ms.merge_sort_iteratif), language="python")
    with c_rc:
        st.markdown('<div class="code-header-rec">🟣 2. Merge Sort Rekursif (Top-Down)</div>', unsafe_allow_html=True)
        st.code(inspect.getsource(ms.merge_sort_rekursif), language="python")

    with st.expander("Lihat Kode Fungsi `merge()`"):
        st.code(inspect.getsource(ms.merge), language="python")
