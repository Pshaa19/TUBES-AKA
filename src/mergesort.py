"""
mergesort.py
Implementasi Sederhana Merge Sort Iteratif (Bottom-Up) & Rekursif (Top-Down)
Kompleksitas Waktu : O(n log n) untuk Best, Average, dan Worst Case
Kompleksitas Ruang : O(n)
"""

import time


def merge(arr, kiri, tengah, kanan, kolom, naik=False):
    """
    Menggabungkan dua bagian list yang sudah terurut:
    - bagian_kiri  : arr[kiri ... tengah]
    - bagian_kanan : arr[tengah + 1 ... kanan]
    """
    bagian_kiri = arr[kiri : tengah + 1]
    bagian_kanan = arr[tengah + 1 : kanan + 1]

    i = 0       # penunjuk elemen di bagian_kiri
    j = 0       # penunjuk elemen di bagian_kanan
    k = kiri    # posisi penulisan kembali ke arr
    perbandingan = 0

    while i < len(bagian_kiri) and j < len(bagian_kanan):
        perbandingan += 1

        if naik:
            ambil_kiri = bagian_kiri[i][kolom] <= bagian_kanan[j][kolom]
        else:
            ambil_kiri = bagian_kiri[i][kolom] >= bagian_kanan[j][kolom]

        if ambil_kiri:
            arr[k] = bagian_kiri[i]
            i += 1
        else:
            arr[k] = bagian_kanan[j]
            j += 1
        k += 1

    # Salin sisa elemen jika salah satu bagian belum habis
    while i < len(bagian_kiri):
        arr[k] = bagian_kiri[i]
        i += 1
        k += 1

    while j < len(bagian_kanan):
        arr[k] = bagian_kanan[j]
        j += 1
        k += 1

    return perbandingan


def merge_sort_iteratif(data, kolom, naik=False):
    """
    1. MERGE SORT ITERATIF (Bottom-Up)
    Mengurutkan dari bawah ke atas tanpa rekursi:
    menggabungkan blok berukuran 1, 2, 4, 8, 16, ... hingga ukuran >= n.
    """
    arr = list(data)
    n = len(arr)
    total_perbandingan = 0

    ukuran = 1
    while ukuran < n:
        for kiri in range(0, n - ukuran, 2 * ukuran):
            tengah = kiri + ukuran - 1
            kanan = min(kiri + 2 * ukuran - 1, n - 1)
            total_perbandingan += merge(arr, kiri, tengah, kanan, kolom, naik)
        ukuran *= 2

    return arr, total_perbandingan


def merge_sort_rekursif(data, kolom, naik=False):
    """
    2. MERGE SORT REKURSIF (Top-Down)
    Membagi list menjadi dua bagian secara rekursif sampai tersisa 1 elemen,
    lalu menggabungkannya kembali menggunakan fungsi merge().
    """
    arr = list(data)

    def urutkan(kiri, kanan):
        # Base case: 1 elemen sudah pasti terurut
        if kiri >= kanan:
            return 0

        tengah = (kiri + kanan) // 2
        cmp_kiri = urutkan(kiri, tengah)
        cmp_kanan = urutkan(tengah + 1, kanan)
        cmp_gabung = merge(arr, kiri, tengah, kanan, kolom, naik)
        return cmp_kiri + cmp_kanan + cmp_gabung

    total_perbandingan = urutkan(0, len(arr) - 1) if len(arr) > 1 else 0
    return arr, total_perbandingan


def buat_worst_case(data_terurut):
    """
    Menyusun urutan Worst-Case bagi Merge Sort (elemen genap di kiri, ganjil di kanan
    secara rekursif) agar setiap proses merge melakukan perbandingan maksimum.
    """
    if len(data_terurut) <= 2:
        return list(data_terurut)
    return buat_worst_case(data_terurut[0::2]) + buat_worst_case(data_terurut[1::2])


def ukur_waktu(fungsi_sort, data, kolom, naik=False, ulang=3):
    """
    Menjalankan algoritma sebanyak K kali (ulang) pada salinan data yang sama,
    lalu mengembalikan: (rata_rata_ms, hasil_terurut, jumlah_perbandingan).
    """
    total_ms = 0.0
    hasil = []
    perbandingan = 0

    for _ in range(ulang):
        salinan = list(data)
        mulai = time.perf_counter()
        hasil, perbandingan = fungsi_sort(salinan, kolom, naik)
        selesai = time.perf_counter()
        total_ms += (selesai - mulai) * 1000.0

    return total_ms / ulang, hasil, perbandingan
