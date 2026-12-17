# Analisis Kompleksitas Algoritma — Merge Sort Statistik Pemain FIFA

Aplikasi web interaktif untuk membandingkan efisiensi *running time* dan operasi perbandingan antara algoritma **Merge Sort Iteratif (*Bottom-Up*)** dan **Merge Sort Rekursif (*Top-Down*)** dalam mengurutkan data statistik pemain sepak bola **FIFA Official Data**.

Dibuat untuk memenuhi **Tugas Besar Mata Kuliah Analisis Kompleksitas Algoritma (AKA)**.

---

## Fitur Utama Aplikasi (Sesuai *Application Requirement*)

1. **Antarmuka Utama & Leaderboard Pemain FIFA**
   - Menampilkan tabel peringkat pemain FIFA yang telah diurutkan lengkap dengan pencarian (*search*), paginasi, jumlah perbandingan (*comparisons*), jumlah operasi *merge*, dan verifikasi kesamaan hasil (*stability & parity check*).
2. **Pemilihan Algoritma: Iteratif & Rekursif**
   - **Run Iterative (Bottom-Up):** Mengurutkan data tanpa rekursi dengan menggabungkan blok berukuran `width = 1, 2, 4, 8, ...`
   - **Run Recursive (Top-Down):** Mengurutkan data dengan pendekatan *Divide and Conquer* secara rekursif.
   - **Run Both (Bandingkan) & Auto Benchmark (Multi-N):** Menjalankan kedua algoritma pada salinan masukan yang identik untuk perbandingan langsung.
3. **Penentuan Ukuran Masukan (*Input Size*) & Skenario Pengujian**
   - Mendukung ukuran masukan kustom (`1` hingga seluruh baris dataset / gabungan ratusan ribu data) maupun *preset chips* (`10`, `100`, `1K`, `5K`, `10K`, `Max`) dan pengulangan rata-rata `K (Loop)`.
   - Mendukung pengujian berbagai kondisi data: **Acak (*Average Case*)**, **Terurut (*Best Case*)**, **Interleaved (*Worst Case Comparisons*)**, **Terbalik (*Reverse*)**, dan **Urutan Asli CSV**.
4. **Tabel Perbandingan *Running Time* Iteratif vs Rekursif**
   - Mencatat rata-rata waktu eksekusi (dalam milidetik presisi tinggi), jumlah perbandingan kunci, serta persentase algoritma yang lebih cepat, lengkap dengan tombol **Unduh CSV**.
5. **Visualisasi Grafik *Running Time* & Animasi *Step-by-Step***
   - Grafik garis interaktif (**Chart.js**) yang memetakan ukuran masukan `n` terhadap rata-rata waktu eksekusi (ms), lengkap dengan tombol **Unduh PNG** untuk lampiran laporan.
   - Fitur **Start Visualization** untuk melihat animasi penggabungan subarray secara *step-by-step* pada kedua versi Merge Sort.

---

## Analisis Kompleksitas Algoritma

| Aspek | Merge Sort Iteratif (*Bottom-Up*) | Merge Sort Rekursif (*Top-Down*) |
| :--- | :--- | :--- |
| **Pendekatan** | Penggabungan blok bertahap (`width = 1, 2, 4, ...`) | *Divide and Conquer* (`T(n) = 2T(n/2) + cn`) |
| **Best Case Time** | $\Theta(n \log n)$ (~$\frac{1}{2} n \log_2 n$ perbandingan) | $\Theta(n \log n)$ (~$\frac{1}{2} n \log_2 n$ perbandingan) |
| **Average Case Time** | $\Theta(n \log n)$ | $\Theta(n \log n)$ |
| **Worst Case Time** | $\Theta(n \log n)$ (~$n \log_2 n - n + 1$ perbandingan) | $\Theta(n \log n)$ (~$n \log_2 n - n + 1$ perbandingan) |
| **Auxiliary Space** | $O(n)$ buffer + $O(1)$ *call stack* | $O(n)$ buffer + $O(\log n)$ *call stack* |
| **Sifat Pengurutan** | *Stable Sort* | *Stable Sort* |

---

## Struktur Proyek

```text
.
├── index.html          # Halaman utama aplikasi web
├── main.css            # Styling dark dashboard & Control Panel
├── main.js             # Kontroler UI, benchmark timer, Chart.js, & visualizer
├── mergesort.js        # Implementasi murni Merge Sort Iteratif & Rekursif
├── csvParser.js        # Parser CSV RFC-4180 & normalisasi atribut statistik FIFA
├── .nojekyll           # Konfigurasi static hosting GitHub Pages
└── data/               # Dataset resmi FIFA (CSV)
```

---

## Cara Menjalankan Secara Lokal

Karena aplikasi memuat file CSV dari folder `data/` menggunakan `fetch()`, jalankan menggunakan HTTP server lokal sederhana:

```bash
# Opsi 1: Menggunakan Python
python -m http.server 8000

# Opsi 2: Menggunakan Node.js
npx serve .
```

Lalu buka `http://localhost:8000` di browser. *(Jika `index.html` dibuka langsung melalui klik ganda `file://`, Anda tetap dapat memuat seluruh CSV melalui tombol **+ Muat File CSV Lokal...** pada Control Panel).*

---

## Cara Deploy ke GitHub Pages

1. Buat repositori publik baru di GitHub (misalnya `Tubes-Analisis-Kompleksitas-Algoritma`).
2. Hubungkan folder ini dan *push* ke GitHub:
   ```bash
   git remote add origin https://github.com/<username>/<nama-repo>.git
   git branch -M main
   git push -u origin main
   ```
3. Buka repositori di GitHub &rarr; **Settings** &rarr; **Pages**.
4. Pada bagian **Build and deployment** &rarr; **Source**, pilih **Deploy from a branch**.
5. Pilih branch **`main`** dan folder **`/ (root)`**, lalu klik **Save**.
6. Tunggu ~1 menit, aplikasi akan aktif di `https://<username>.github.io/<nama-repo>/`.
