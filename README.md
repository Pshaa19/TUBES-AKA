---
title: Merge Sort FIFA Stats - Tubes AKA
emoji: ⚽
colorFrom: yellow
colorTo: purple
sdk: streamlit
sdk_version: "1.40.0"
app_file: app.py
pinned: false
---

# ⚽ Analisis Kompleksitas Algoritma — Merge Sort Statistik Pemain FIFA (Python + Streamlit)

Aplikasi web berbasis **Python & Streamlit** untuk membandingkan efisiensi *running time* dan jumlah operasi perbandingan antara **Merge Sort Iteratif (*Bottom-Up*)** dan **Merge Sort Rekursif (*Top-Down*)** dalam mengurutkan data statistik pemain sepak bola **FIFA Official Data**.

Dibuat untuk memenuhi **Tugas Besar Mata Kuliah Analisis Kompleksitas Algoritma (AKA) — Kelompok 8**.

---

## 🌐 Link Aplikasi Live (Bisa Langsung Digunakan)

👉 **https://pshaa19.github.io/TUBES-AKA/**

*(Kode Python `app.py` dan `mergesort.py` dijalankan langsung di browser melalui **Stlite / Pyodide WebAssembly** di GitHub Pages, serta tetap kompatibel dijalankan lewat `streamlit run app.py`, Streamlit Cloud, maupun Hugging Face Spaces).*

---

## Struktur Kode (Mudah Dipahami)

```text
.
├── mergesort.py            # Implementasi sederhana Merge Sort Iteratif & Rekursif (~115 baris)
├── app.py                  # Antarmuka dashboard Streamlit
├── style.css               # Tema visual dark dashboard modern
├── requirements.txt        # Daftar pustaka Python (streamlit, pandas, matplotlib)
├── .streamlit/config.toml  # Konfigurasi tema gelap Control Panel
├── index.html              # Pemanggil Stlite agar app.py berjalan langsung di GitHub Pages
└── data/                   # Dataset resmi FIFA (FIFA 20 s.d. FIFA 23 CSV)
```

---

## Fitur Aplikasi (Sesuai *Application Requirement*)

1. **Antarmuka Utama & Control Panel:** Pengaturan dataset, atribut statistik pemain (`Overall`, `Potential`, `Special`, `Value`, `Wage`, `Finishing`, `SprintSpeed`, dll.), serta arah urutan.
2. **Pilihan Metode Algoritma:** Dapat memilih **Iteratif (*Bottom-Up*)**, **Rekursif (*Top-Down*)**, atau **Keduanya** sekaligus.
3. **Penentuan *Input Size* (`n`) & Skenario Kondisi Data:** Mendukung ukuran masukan kustom, rata-rata `K` pengulangan, fitur **Auto Benchmark (Multi-N)**, serta skenario *Average Case*, *Best Case*, *Worst Case*, dan *Reverse*.
4. **Tabel Perbandingan *Running Time*:** Menampilkan waktu eksekusi rata-rata (ms), jumlah perbandingan (*comparisons*), dan algoritma tercepat, lengkap dengan tombol **Unduh CSV**.
5. **Visualisasi Grafik *Running Time*:** Grafik garis perbandingan Iteratif vs Rekursif beserta tombol **Unduh Grafik PNG** untuk lampiran laporan.

---

## Cara Menjalankan Secara Lokal

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## Cara Deploy Gratis Agar Bisa Diakses Orang Lain

### Opsi A: Streamlit Community Cloud *(Paling Cepat — Terhubung Langsung ke GitHub)*
1. *Push* kode ini ke repositori GitHub Anda (`https://github.com/Pshaa19/TUBES-AKA`).
2. Buka https://share.streamlit.io dan login dengan akun **GitHub**.
3. Klik **Create app** &rarr; pilih repo `Pshaa19/TUBES-AKA`, branch `main`, dan Main file path `app.py` &rarr; klik **Deploy**.
4. Dalam ~1 menit aplikasi langsung online dan setiap `git push` ke GitHub akan otomatis meng-update aplikasinya!

### Opsi B: Hugging Face Spaces *(Sesuai Slot LMS GitHub/HuggingFace)*
1. Buka https://huggingface.co/new-space &rarr; beri nama Space, pilih SDK **Streamlit**, set **Public**, lalu klik **Create Space**.
2. Upload file `app.py`, `mergesort.py`, `requirements.txt`, `README.md`, dan folder `data/` (atau hubungkan lewat `git push`).


## Cara Deploy Gratis Agar Bisa Diakses Orang Lain

### Opsi A: Streamlit Community Cloud *(Paling Cepat — Terhubung Langsung ke GitHub)*
1. *Push* kode ini ke repositori GitHub Anda (`https://github.com/Pshaa19/TUBES-AKA`).
2. Buka https://share.streamlit.io dan login dengan akun **GitHub**.
3. Klik **Create app** &rarr; pilih repo `Pshaa19/TUBES-AKA`, branch `main`, dan Main file path `app.py` &rarr; klik **Deploy**.
4. Dalam ~1 menit aplikasi langsung online dan setiap `git push` ke GitHub akan otomatis meng-update aplikasinya!

### Opsi B: Hugging Face Spaces *(Sesuai Slot LMS GitHub/HuggingFace)*
1. Buka https://huggingface.co/new-space &rarr; beri nama Space, pilih SDK **Streamlit**, set **Public**, lalu klik **Create Space**.
2. Upload file `app.py`, `mergesort.py`, `requirements.txt`, `README.md`, dan folder `data/` (atau hubungkan lewat `git push`).