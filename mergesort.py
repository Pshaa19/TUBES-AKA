"""
mergesort.py
Implementasi Algoritma Merge Sort Iteratif (Bottom-Up) dan Rekursif (Top-Down)
beserta pembacaan data statistik pemain FIFA.

Kompleksitas Waktu : O(n log n) untuk Best, Average, dan Worst Case
Kompleksitas Ruang : O(n)
"""

import csv
import random
import re
import time


# =============================================================================
# 1. FUNGSI INTI MERGE SORT (ITERATIF & REKURSIF)
# =============================================================================

def merge(arr, left, mid, right, ascending=False):
    """
    Menggabungkan dua bagian list yang sudah terurut:
    - Bagian kiri  : arr[left ... mid]
    - Bagian kanan : arr[mid + 1 ... right]
    Mengembalikan jumlah operasi perbandingan (comparisons).
    """
    bagian_kiri = arr[left : mid + 1]
    bagian_kanan = arr[mid + 1 : right + 1]

    i = 0  # indeks untuk bagian_kiri
    j = 0  # indeks untuk bagian_kanan
    k = left  # indeks penulisan kembali ke arr
    comparisons = 0

    while i < len(bagian_kiri) and j < len(bagian_kanan):
        comparisons += 1

        if ascending:
            # Gunakan <= agar urutan tetap STABLE (elemen bernilai sama tidak tertukar)
            pilih_kiri = bagian_kiri[i]["nilai"] <= bagian_kanan[j]["nilai"]
        else:
            # Descending (terbesar ke terkecil), gunakan >= agar tetap STABLE
            pilih_kiri = bagian_kiri[i]["nilai"] >= bagian_kanan[j]["nilai"]

        if pilih_kiri:
            arr[k] = bagian_kiri[i]
            i += 1
        else:
            arr[k] = bagian_kanan[j]
            j += 1
        k += 1

    # Salin sisa elemen bagian_kiri (jika masih ada)
    while i < len(bagian_kiri):
        arr[k] = bagian_kiri[i]
        i += 1
        k += 1

    # Salin sisa elemen bagian_kanan (jika masih ada)
    while j < len(bagian_kanan):
        arr[k] = bagian_kanan[j]
        j += 1
        k += 1

    return comparisons


def merge_sort_iterative(data, ascending=False):
    """
    ALGORITMA 1: Merge Sort Iteratif (Bottom-Up)
    Mengurutkan data tanpa rekursi dengan menggabungkan blok kecil ke besar:
    ukuran blok (width) = 1, 2, 4, 8, 16, ... hingga width >= n.
    """
    arr = list(data)  # salin agar data asli tidak berubah
    n = len(arr)
    total_comparisons = 0

    width = 1
    while width < n:
        for left in range(0, n - width, 2 * width):
            mid = left + width - 1
            right = min(left + 2 * width - 1, n - 1)
            total_comparisons += merge(arr, left, mid, right, ascending)
        width *= 2

    return arr, total_comparisons


def merge_sort_recursive(data, ascending=False):
    """
    ALGORITMA 2: Merge Sort Rekursif (Top-Down)
    Menggunakan strategi Divide and Conquer:
    1. Divide  : Bagi list menjadi dua bagian (kiri & kanan) sampai tersisa 1 elemen
    2. Conquer : Urutkan bagian kiri dan kanan secara rekursif
    3. Combine : Gabungkan keduanya dengan fungsi merge()
    """
    arr = list(data)  # salin agar data asli tidak berubah
    n = len(arr)

    def sort_rekursif(left, right):
        # Base case: jika hanya 1 elemen atau kosong, sudah terurut
        if left >= right:
            return 0

        mid = (left + right) // 2
        cmp_kiri = sort_rekursif(left, mid)
        cmp_kanan = sort_rekursif(mid + 1, right)
        cmp_gabung = merge(arr, left, mid, right, ascending)
        return cmp_kiri + cmp_kanan + cmp_gabung

    total_comparisons = sort_rekursif(0, n - 1) if n > 1 else 0
    return arr, total_comparisons


# =============================================================================
# 2. PENGUKURAN WAKTU EKSEKUSI & PENYIAPAN SKENARIO UJI
# =============================================================================

def buat_urutan_worst_case(sorted_list):
    """
    Menyusun ulang list terurut menjadi skenario Worst-Case bagi Merge Sort
    (memisahkan indeks genap ke kiri dan ganjil ke kanan secara berulang,
    sehingga setiap proses merge harus membandingkan elemen sampai akhir).
    """
    if len(sorted_list) <= 2:
        return list(sorted_list)

    kiri = sorted_list[0::2]   # elemen berindeks genap
    kanan = sorted_list[1::2]  # elemen berindeks ganjil
    return buat_urutan_worst_case(kiri) + buat_urutan_worst_case(kanan)


def siapkan_data_uji(daftar_pemain, ukuran_n, skenario="Acak (Average Case)", ascending=False):
    """
    Menyiapkan potongan data berukuran n sesuai kondisi input yang dipilih user.
    """
    if not daftar_pemain or ukuran_n <= 0:
        return []

    total = len(daftar_pemain)

    if skenario == "Urutan Asli CSV":
        potongan = [daftar_pemain[i % total] for i in range(ukuran_n)]
        return potongan

    # Gunakan seed tetap agar perbandingan Iteratif vs Rekursif selalu adil & konsisten
    rng = random.Random(2026 + ukuran_n)
    indeks_acak = list(range(total))
    rng.shuffle(indeks_acak)
    potongan = [daftar_pemain[indeks_acak[i % total]] for i in range(ukuran_n)]

    if skenario == "Acak (Average Case)":
        return potongan

    if skenario == "Terurut (Best Case)":
        terurut, _ = merge_sort_iterative(potongan, ascending=ascending)
        return terurut

    if skenario == "Terbalik (Reverse)":
        terbalik, _ = merge_sort_iterative(potongan, ascending=not ascending)
        return terbalik

    if skenario == "Berselang-seling (Worst Case)":
        terurut, _ = merge_sort_iterative(potongan, ascending=ascending)
        return buat_urutan_worst_case(terurut)

    return potongan


def ukur_waktu_ms(fungsi_sort, data_uji, ascending=False, jumlah_loop=5):
    """
    Menjalankan fungsi_sort sebanyak K kali (jumlah_loop) pada salinan data yang sama,
    lalu mengembalikan: (rata_rata_ms, hasil_terurut, jumlah_perbandingan).
    """
    total_waktu_ms = 0.0
    hasil_akhir = []
    comparisons = 0

    for _ in range(jumlah_loop):
        salinan = list(data_uji)  # salin di luar timer agar adil

        mulai = time.perf_counter()
        hasil_akhir, comparisons = fungsi_sort(salinan, ascending)
        selesai = time.perf_counter()

        total_waktu_ms += (selesai - mulai) * 1000.0

    rata_rata_ms = total_waktu_ms / jumlah_loop
    return rata_rata_ms, hasil_akhir, comparisons


# =============================================================================
# 3. PEMBACAAN & PEMBERSIHAN DATA CSV STATISTIK PEMAIN FIFA
# =============================================================================

KOLOM_STATISTIK = {
    "Overall": "Overall Rating (OVR)",
    "Potential": "Potential Rating (POT)",
    "Special": "Total Statistik (Special)",
    "Value": "Market Value (€)",
    "Wage": "Weekly Wage (€)",
    "Release Clause": "Release Clause (€)",
    "Age": "Usia Pemain (Age)",
    "Height": "Tinggi Badan (cm)",
    "Weight": "Berat Badan (kg)",
    "International Reputation": "International Reputation (1-5)",
    "Skill Moves": "Skill Moves (1-5)",
    "Weak Foot": "Weak Foot (1-5)",
    "Finishing": "Finishing",
    "Dribbling": "Dribbling",
    "ShortPassing": "Short Passing",
    "BallControl": "Ball Control",
    "Acceleration": "Acceleration",
    "SprintSpeed": "Sprint Speed",
    "ShotPower": "Shot Power",
    "Stamina": "Stamina",
    "Strength": "Strength",
    "Vision": "Vision",
    "Penalties": "Penalties",
    "Composure": "Composure",
    "StandingTackle": "Standing Tackle",
    "GKDiving": "GK Diving",
    "GKReflexes": "GK Reflexes",
}


def konversi_nilai_statistik(teks_mentah, nama_kolom):
    """
    Mengubah teks statistik FIFA (seperti '€107.5M', '€250K', '189cm', '82kg', '88.0')
    menjadi angka float murni agar dapat diurutkan dengan benar.
    """
    if teks_mentah is None:
        return 0.0
    teks = str(teks_mentah).strip()
    if not teks or teks.lower() == "nan":
        return 0.0

    # Format mata uang Euro FIFA: €91M, €115K, €500
    if nama_kolom in ("Value", "Wage", "Release Clause"):
        bersih = teks.replace("€", "").replace(",", "").strip().upper()
        pengali = 1.0
        if bersih.endswith("M"):
            pengali = 1_000_000.0
            bersih = bersih[:-1]
        elif bersih.endswith("K"):
            pengali = 1_000.0
            bersih = bersih[:-1]
        try:
            return float(bersih) * pengali
        except ValueError:
            return 0.0

    # Format tinggi badan: '189cm' atau "6'2"
    if nama_kolom == "Height":
        if teks.endswith("cm"):
            try:
                return float(teks[:-2])
            except ValueError:
                return 0.0
        cocok = re.match(r"^(\d+)'(\d+)", teks)
        if cocok:
            kaki, inci = int(cocok.group(1)), int(cocok.group(2))
            return round((kaki * 12 + inci) * 2.54, 1)

    # Format berat badan: '82kg' atau '181lbs'
    if nama_kolom == "Weight":
        if teks.lower().endswith("kg"):
            try:
                return float(teks[:-2])
            except ValueError:
                return 0.0
        if teks.lower().endswith("lbs"):
            try:
                return round(float(teks[:-3]) * 0.453592, 1)
            except ValueError:
                return 0.0

    try:
        return float(teks)
    except ValueError:
        return 0.0


def format_tampilan_nilai(angka, nama_kolom):
    """Memformat angka kembali menjadi tampilan rapi untuk tabel UI."""
    if nama_kolom in ("Value", "Wage", "Release Clause"):
        if angka >= 1_000_000:
            juta = angka / 1_000_000
            return f"€{juta:g}M"
        if angka >= 1_000:
            ribu = angka / 1_000
            return f"€{ribu:g}K"
        return f"€{int(angka)}"
    if nama_kolom == "Height":
        return f"{int(round(angka))} cm" if angka > 0 else "-"
    if nama_kolom == "Weight":
        return f"{int(round(angka))} kg" if angka > 0 else "-"
    if angka == int(angka):
        return str(int(angka))
    return f"{angka:.1f}"


def bersihkan_teks_html(teks):
    """Menghapus tag HTML pada kolom Position seperti '<span class="pos pos15">LCM' -> 'LCM'."""
    if not teks:
        return "-"
    hasil = re.sub(r"<[^>]*>", "", str(teks)).strip()
    return hasil if hasil and hasil.lower() != "nan" else "-"


def bersihkan_nama_pemain(nama):
    """Membersihkan spasi non-breaking dan angka edisi di depan nama (misal '22 Paulinho')."""
    if not nama:
        return "Unknown"
    teks = str(nama).replace("\xa0", " ").strip()
    return re.sub(r"^\d{2}\s+", "", teks)


def baca_file_csv_fifa(jalur_file, label_edisi="FIFA"):
    """
    Membaca file CSV FIFA dan mengembalikan:
    - baris_mentah : list dictionary dari CSV
    - kolom_tersedia : list nama kolom statistik yang bisa diurutkan
    """
    with open(jalur_file, mode="r", encoding="utf-8-sig", newline="") as f:
        pembaca = csv.DictReader(f)
        daftar_header = pembaca.fieldnames or []
        baris_mentah = list(pembaca)

    for b in baris_mentah:
        b["_edisi"] = label_edisi

    kolom_tersedia = [k for k in KOLOM_STATISTIK if k in daftar_header]
    return baris_mentah, kolom_tersedia


def bentuk_data_siap_urut(baris_mentah, kolom_pilihan):
    """
    Mengubah baris CSV menjadi dictionary sederhana yang siap dimasukkan ke Merge Sort.
    """
    hasil = []
    for idx, b in enumerate(baris_mentah):
        nilai_numerik = konversi_nilai_statistik(b.get(kolom_pilihan, "0"), kolom_pilihan)
        klub = b.get("Club", "")
        if not klub or klub.lower() == "nan":
            klub = "Free Agent"

        hasil.append({
            "id_urut_awal": idx,
            "nama": bersihkan_nama_pemain(b.get("Name", "")),
            "negara": b.get("Nationality", "-"),
            "klub": klub,
            "posisi": bersihkan_teks_html(b.get("Position") or b.get("Best Position", "-")),
            "usia": int(konversi_nilai_statistik(b.get("Age", "0"), "Age")),
            "overall": int(konversi_nilai_statistik(b.get("Overall", "0"), "Overall")),
            "edisi": b.get("_edisi", "FIFA"),
            "nilai": nilai_numerik,
            "tampilan_nilai": format_tampilan_nilai(nilai_numerik, kolom_pilihan),
        })
    return hasil
