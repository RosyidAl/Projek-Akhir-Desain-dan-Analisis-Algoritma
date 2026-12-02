# Perbandingan Greedy, Held–Karp, dan Brute Force pada MCOP Wisata Surakarta

[![Python](https://img.shields.io/badge/Python-3.10%2B%20(Pure%20Stdlib)-3776AB?logo=python&logoColor=white)](#cara-menjalankan)
[![Model](https://img.shields.io/badge/Model-MCOP%20%2F%20TTDP-0F766E)](#formulasi-masalah)
[![Target Jurnal](https://img.shields.io/badge/Target%20Jurnal-JIP%20Polinema-1D4ED8)](https://jurnal.polinema.ac.id/index.php/jip/)

Repositori **Final Project** mata kuliah **Desain dan Analisis Algoritma (DAA)** — Kelompok 2, Program Studi Informatika, Fakultas Teknologi Informasi dan Sains Data (FATISDA), Universitas Sebelas Maret (UNS).

> **Target Publikasi:** [Jurnal Informatika Polinema (JIP)](https://jurnal.polinema.ac.id/index.php/jip/) — ISSN: `2614-6371` | E-ISSN: `2407-070X`

---

## Navigasi Cepat Luaran Proyek

| Luaran | Deskripsi | Tautan Langsung |
| :--- | :--- | :--- |
| **Artikel Ilmiah** | Naskah lengkap format JIP Polinema (IMRAD) | [`artikel/Artikel Kelompok 2 DAA.pdf`](./artikel/Artikel%20Kelompok%202%20DAA.pdf) · [Folder `artikel/`](./artikel/) |
| **Slide Presentasi** | Materi presentasi akhir Kelompok 2 DAA | [`presentasi/PPT Kelompok 2 DAA.pdf`](./presentasi/PPT%20Kelompok%202%20DAA.pdf) · [Folder `presentasi/`](./presentasi/) |
| **Ringkasan Hasil Pengujian** | Laporan hasil benchmark, tabel komparasi, & analisis temuan | [`hasil pengujian/ringkasan_hasil_480menit_100ribu.md`](./hasil%20pengujian/ringkasan_hasil_480menit_100ribu.md) · [Folder `hasil pengujian/`](./hasil%20pengujian/) |
| **Visualisasi Grafik** | Grafik 300 DPI (skor/gap, *space-time trade-off*, peta rute) | [Folder `hasil pengujian/figures/`](./hasil%20pengujian/figures/) |
| **Jurnal Tujuan** | Laman resmi Jurnal Informatika Polinema (JIP) | [https://jurnal.polinema.ac.id/index.php/jip/](https://jurnal.polinema.ac.id/index.php/jip/) |

---

## Objektif Utama

Penelitian ini bertujuan untuk **menentukan algoritma yang paling seimbang antara kualitas rute (optimalitas) dan biaya komputasi** dalam menyusun rencana perjalanan wisata siang satu hari di Kota Surakarta.

Secara spesifik, repositori ini menjawab tiga objektif utama:
1. **Pemodelan Matematis Realistis (MCOP):** Memodelkan perencanaan wisata satu hari di Kota Surakarta sebagai *Multi-Constrained Orienteering Problem* (MCOP) dengan dua kendala sumber daya yang sama-sama aktif—batas waktu ($T_{\max} = 480$ menit) dan batas anggaran ($B_{\max} = \text{Rp100.000}$)—di mana pemilihan destinasi dan pengurutan kunjungan diselesaikan secara simultan.
2. **Evaluasi Komparatif yang Adil & Transparan:** Mengimplementasikan dan membandingkan empat varian **Greedy**, **Held–Karp** (Dynamic Programming + Bitmask dengan dominasi Pareto), dan **Brute Force** (DFS + pemangkasan kelayakan) menggunakan **Python murni** (tanpa pustaka optimasi eksternal) pada satu kontainer Linux LXC yang identik.
3. **Pengukuran *Optimality Gap* & *Space-Time Trade-off*:** Membuktikan solusi optimal global melalui kesesuaian dua metode eksak (Held–Karp dan Brute Force), mengukur celah optimalitas (*optimality gap*) setiap varian Greedy terhadap solusi optimal terbukti, serta memetakan pertukaran waktu eksekusi dan konsumsi memori antaralgoritma.

---

## Formulasi Masalah

* **Depot (Titik Awal & Akhir):** Stasiun Solo Balapan (`Node 0`).
* **Kandidat Destinasi:** 17 POI wisata siang Kota Surakarta (`Node 1–17`) hasil kurasi data Dinas Pariwisata Kota Surakarta.
* **Moda Transportasi:** Ojek daring sepeda motor (graf berarah asimetris 306 busur; jarak & waktu tempuh dari OSRM berbasis OpenStreetMap).
* **Skor Daya Tarik ($S_i$):** Dihitung dengan pembobotan **AHP–SAW** dari rating ($w_1 = 2/3$) dan transformasi logaritma jumlah ulasan Google Maps ($w_2 = 1/3$).
* **Struktur Biaya:** Tarif ojek daring Zona I sesuai **Kepmenhub KP 667/2022**, **KP 1001/2022**, dan batas biaya aplikasi 8% sesuai **Perpres No. 27 Tahun 2026**, digabungkan dengan Harga Tiket Masuk (HTM) tujuan (*Visit Cost*).
* **Batasan Skenario Uji:**
  * Waktu maksimal ($T_{\max}$): **480 menit** (8 jam, rentang 08.00–16.00 WIB).
  * Biaya maksimal ($B_{\max}$): **Rp100.000** (ongkos ojek daring + HTM; tidak termasuk makan/belanja).
* **Fungsi Tujuan & Aturan Pemecah Seri (*Lexicographic Tie-Breaking*):**
  1. **Utama ($Z_1$):** Maksimalkan total skor daya tarik ($\max Z_1$).
  2. **Sekunder ($Z_2$):** Jika $Z_1$ seri, minimalkan total biaya ($\min Z_2$).
  3. **Tersier ($Z_3$):** Jika $Z_1$ dan $Z_2$ seri, minimalkan total waktu perjalanan dan kunjungan ($\min Z_3$).

> **Catatan Ruang Lingkup:** Model bersifat deterministik, satu rute, satu moda, dan belum memodelkan jendela waktu (*time windows*) jam buka spesifik per destinasi.

---

## Algoritma yang Dibandingkan

Seluruh algoritma menggunakan aritmetika *exact scaled integer* berbasis modul `decimal` untuk mencegah galat *floating-point* pada pengecekan kendala dan pemecahan seri.

| Pendekatan | Varian / Mekanisme | Fokus / Strategi | Kompleksitas Waktu (*Worst Case*) | Ruang Tambahan |
| :--- | :--- | :--- | :---: | :---: |
| **Greedy** | `Greedy-Score` | Memilih $S_j$ tertinggi secara langsung | $O(n^2)$ | $O(n)$ |
| **Greedy** | `Greedy-Time` | Memilih rasio $S_j / (t_{ij} + c_j)$ tertinggi | $O(n^2)$ | $O(n)$ |
| **Greedy** | `Greedy-Cost` | Memilih rasio $S_j / \text{VC}_{ij}$ tertinggi | $O(n^2)$ | $O(n)$ |
| **Greedy** | `Greedy-Combined` | Memilih rasio $S_j / ((t_{ij}+c_j)/T_{\max} + \text{VC}_{ij}/B_{\max})$ tertinggi | $O(n^2)$ | $O(n)$ |
| **Held–Karp** | DP Bitmask + *Pareto Frontier* | State $(M, i)$ menyimpan label $(b, t)$ tak terdominasi + pemangkasan batas bawah pulang | $O(n^3 + n^2 \cdot 2^n \cdot L(n + L))$ | $O(n^2 \cdot 2^n \cdot L)$ |
| **Brute Force** | DFS + Pemangkasan Kelayakan | Penelusuran seluruh permutasi layak dengan cek sisa waktu & biaya pulang | $O(n \cdot n!)$ | $O(n)$ |

*Keterangan: $n = 17$ kandidat POI; $L$ adalah ukuran maksimum label Pareto per state ($L = 6$ pada skenario uji).*

---

## Ringkasan Hasil Pengujian

Pengujian dijalankan pada kontainer **Linux LXC (Proxmox VE)** — Ubuntu 25.04, Intel Core i7-9700 @ 3,00 GHz (2 vCPU), RAM 2,0 GiB, Python 3.13.3 murni. Rincian lengkap tersedia pada [`hasil pengujian/ringkasan_hasil_480menit_100ribu.md`](./hasil%20pengujian/ringkasan_hasil_480menit_100ribu.md).

| Algoritma | POI | Skor ($Z_1$) | Gap $Z_1$ | Biaya ($Z_2$) | Waktu ($Z_3$) | Median Waktu | Memori Puncak (`tracemalloc`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Greedy-Score** | 4 | 375,72 | 41,42% | Rp90.000 | 273,72 m | 0,03892 ms | 1,32 KiB |
| **Greedy-Time** | 5 | 465,36 | 27,45% | Rp98.000 | 305,99 m | 0,04989 ms | 1,80 KiB |
| **Greedy-Cost** | 7 | 641,42 | 0,00% | Rp88.000 | 435,21 m | 0,06087 ms | 1,86 KiB |
| **Greedy-Combined** | 7 | 640,16 | 0,20% | Rp89.500 | 431,89 m | 0,06866 ms | 1,88 KiB |
| **Held–Karp (DP + Pareto)** | **7** | **641,42** | **0,00%** | **Rp88.000** | **425,97 m** | **300,54 ms** | **8.739,40 KiB** *(8,53 MiB)* |
| **Brute Force (DFS Pruning)** | **7** | **641,42** | **0,00%** | **Rp88.000** | **425,97 m** | **15.010,97 ms** | **3,55 KiB** |

### Temuan Utama
* **Rute Optimal Global Terbukti:** Held–Karp dan Brute Force menghasilkan rute yang **100% identik** (`[0, 11, 4, 6, 15, 17, 16, 7, 0]`):
  > *Stasiun Solo Balapan → Masjid Raya Sheikh Zayed → Museum Lokananta → Museum Private Tumurun → Kampung Batik Kauman → Pasar Gede Hardjonagoro → Benteng Vastenburg → Monumen Pers Nasional → Stasiun Solo Balapan*
* **Keseimbangan Terbaik (Held–Karp):** Berjalan **49,95× lebih cepat** daripada Brute Force (`300,54 ms` vs `15.010,97 ms`) dengan jaminan optimalitas global, dengan kompensasi konsumsi memori puncak yang lebih besar (`8,53 MiB` vs `3,55 KiB`).
* **Sensitivitas Heuristik Greedy:** Seluruh varian Greedy selesai di bawah `0,07 ms` dan `< 2 KiB`, tetapi kualitasnya sangat bergantung pada fungsi seleksi. `Greedy-Cost` menyamai skor dan biaya optimal (gap `0%`), namun durasinya `9,24` menit lebih lama karena sifat *myopic* dalam pengurutan rute.

### Berkas Log & Visualisasi di [`hasil pengujian/`](./hasil%20pengujian/)
* **Laporan Ringkasan:** [`ringkasan_hasil_480menit_100ribu.md`](./hasil%20pengujian/ringkasan_hasil_480menit_100ribu.md)
* **Log Mentah:** [`greedy_480_100000.txt`](./hasil%20pengujian/greedy_480_100000.txt) · [`held_karp_benchmark_480_100000.txt`](./hasil%20pengujian/held_karp_benchmark_480_100000.txt) · [`held_karp_480_100000.json`](./hasil%20pengujian/held_karp_480_100000.json) · [`brute_force_480_100000.txt`](./hasil%20pengujian/brute_force_480_100000.txt)
* **Grafik (PNG 300 DPI):** [`fig1_perbandingan_skor_gap.png`](./hasil%20pengujian/figures/fig1_perbandingan_skor_gap.png) · [`fig2_spacetime_tradeoff.png`](./hasil%20pengujian/figures/fig2_spacetime_tradeoff.png) · [`fig3_perbandingan_rute_spasial.png`](./hasil%20pengujian/figures/fig3_perbandingan_rute_spasial.png)

---

## Cara Menjalankan

Pastikan menggunakan **Python 3.10+** (diuji pada Python 3.13.3; tidak memerlukan instalasi paket eksternal) dan jalankan perintah dari direktori root repositori:

```bash
# 1. Benchmark 4 varian algoritma Greedy (5 pengukuran x 1.000 iterasi)
python src/algorithm/greedy/run_greedy.py

# 2. Menjalankan solver Held–Karp MCOP pada skenario uji utama (480 menit, Rp100.000)
python src/algorithm/held-karp/held_karp_mcop.py --data-dir data --budget 100000 --max-minutes 480

# 3. Menjalankan unit test verifikasi solver Held–Karp
python -m unittest src/algorithm/held-karp/test_held_karp_mcop.py

# 4. Benchmark Brute Force (DFS + pemangkasan kelayakan)
python src/algorithm/brute_force/run_brute_force.py

# 5. Verifikasi integritas dataset TTDP/MCOP
python src/data_prep/verify_ttdp_dataset.py
```

---

## Struktur Repositori

```text
.
├── artikel/                   # Naskah artikel ilmiah final (format JIP Polinema)
│   └── Artikel Kelompok 2 DAA.pdf
├── presentasi/                # Slide presentasi proyek akhir
│   └── PPT Kelompok 2 DAA.pdf
├── hasil pengujian/           # Laporan ringkasan, log benchmark mentah, JSON output, & grafik 300 DPI
│   ├── figures/               # Grafik perbandingan skor/gap, space-time trade-off, dan peta rute
│   ├── ringkasan_hasil_480menit_100ribu.md
│   ├── greedy_480_100000.txt
│   ├── held_karp_benchmark_480_100000.txt
│   ├── held_karp_480_100000.json
│   └── brute_force_480_100000.txt
├── data/                      # Dataset 18 simpul (depot + 17 POI), matriks OSRM, biaya, & skor AHP–SAW
├── referensi/                 # Regulasi resmi (Kepmenhub KP 667/2022, KP 1001/2022, Perpres 27/2026) & literatur
└── src/
    ├── core/                  # Loader dataset, validator kelayakan MCOP, & utilitas benchmark
    ├── data_prep/             # Skrip penghitungan skor AHP–SAW & verifikasi dataset
    └── algorithm/
        ├── greedy/            # Implementasi & runner 4 varian Greedy
        ├── held-karp/         # Solver Held–Karp DP Bitmask + Pareto & unit test
        └── brute_force/       # Implementasi & runner Brute Force DFS Pruning
```

---

## Tim Penulis (Kelompok 2 DAA)

Program Studi Informatika, Fakultas Teknologi Informasi dan Sains Data (FATISDA), Universitas Sebelas Maret (UNS):

| Nama | Email |
| :--- | :--- |
| **Rosyid Al Ansorri** | `rosyidalansorri@student.uns.ac.id` |
| **Muhammad Haidar Amru** | `haidaramru@student.uns.ac.id` |
| **Tunjung Irawan** | `tunjungirawan@student.uns.ac.id` |
