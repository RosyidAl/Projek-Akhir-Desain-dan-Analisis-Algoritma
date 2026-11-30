# Laporan Hasil Pengujian Algoritma MCOP Rute Wisata Solo

## 1. Konfigurasi Pengujian dan Protokol Evaluasi
- **Model Masalah**: *Single-Objective Multi-Constrained Orienteering Problem* (MCOP)
- **Depot (Titik Awal & Akhir)**: Stasiun Solo Balapan (`Node 0`)
- **Jumlah Kandidat POI**: 17 POI (`Node 1-17`)
- **Batas Waktu Maksimal ($T_{\max}$)**: `480` menit (8 jam)
- **Batas Biaya Maksimal ($B_{\max}$)**: `Rp 100.000`
- **Fungsi Tujuan & Aturan Pemecah Seri**:
  - **Tujuan Utama ($Z_1$)**: Maksimalkan total skor daya tarik POI ($\max Z_1$).
  - **Aturan Pemecah Seri (*Tie-Breaking Rule*)**: Apabila $Z_1$ seri, pilih total biaya terkecil ($\min Z_2$), lalu total waktu terkecil ($\min Z_3$).
- **Presisi Numerik**: Seluruh algoritma (Greedy, Held-Karp, Brute Force) menggunakan aritmetika *exact scaled integer* berbasis `Decimal` (bebas galat *floating-point* pada cek kelayakan Eq. 14-16 dan perbandingan seri).
- **Protokol Benchmark** (mengikuti Johnson 2002; McGeoch 2012; sinkron dengan Bab 2.8):
  - **Greedy (4 varian)**: `5` pengukuran x `1.000` iterasi (median, min-max) + `tracemalloc` pada eksekusi terpisah.
  - **Held-Karp (DP Bitmask + Pareto)**: `5` pengukuran x `1` iterasi (median, min-max) + `tracemalloc` pada eksekusi terpisah.
  - **Brute Force (DFS Pruning)**: `3` pengukuran x `1` iterasi (median, min-max) + `tracemalloc` pada eksekusi terpisah.
- **Lingkungan Eksekusi**: Python `3.13.3` murni pada kontainer Linux LXC (tanpa pustaka optimasi eksternal).

---

## 2. Tabel Perbandingan Utama (Siap untuk Bagian *Results*)

| Algoritma | POI | Skor ($Z_1$) | Gap $Z_1$ | Biaya ($Z_2$) | Waktu ($Z_3$) | Pengujian | Median (ms) | Min-Max (ms) | Memori Puncak | Beban Kerja (Independen Perangkat) | Valid |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| **Greedy-Score** | 4 | 375.72 | 41.42% | Rp 90.000 | 273.72 m | 5 x 1.000 | 0.03892 | 0.0389-0.0394 | 1.32 KB | 75 evaluasi kandidat | OK |
| **Greedy-Time** | 5 | 465.36 | 27.45% | Rp 98.000 | 305.99 m | 5 x 1.000 | 0.04989 | 0.0492-0.0521 | 1.80 KB | 87 evaluasi kandidat | OK |
| **Greedy-Cost** | 7 | 641.42 | 0.00% | Rp 88.000 | 435.21 m | 5 x 1.000 | 0.06087 | 0.0608-0.0619 | 1.86 KB | 108 evaluasi kandidat | OK |
| **Greedy-Combined** | 7 | 640.16 | 0.20% | Rp 89.500 | 431.89 m | 5 x 1.000 | 0.06866 | 0.0684-0.0704 | 1.88 KB | 108 evaluasi kandidat | OK |
| **Held-Karp (DP + Pareto)** | 7 | **641.42** | **0.00%** | **Rp 88.000** | **425.97 m** | 5 x 1 | **300.54** | 296.25-307.66 | **8,739.40 KB** *(8.53 MB)* | 29,717 state; 439,824 transisi; 22,023 label puncak | OK |
| **Brute Force (DFS Pruning)** | 7 | **641.42** | **0.00%** | **Rp 88.000** | **425.97 m** | 3 x 1 | **15,010.97** | 15,009.41-15,052.22 | **3.55 KB** | 3,537,883 rute parsial; 36,945,711 cek Eq. 16 | OK |

> **Catatan *Optimality Gap* (Eq. 17):** Nilai Gap mengukur selisih relatif terhadap tujuan utama $Z_1^*$. Meskipun `Greedy-Cost` mencapai Gap $Z_1 = 0.00\%$ ($641.42$) dan biaya $Z_2 = \text{Rp }88.000$, urutan kunjungannya lebih lambat `9.24` menit dibandingkan rute optimal hasil pemecah seri Held-Karp dan Brute Force (`435.21` m vs `425.97` m).

---

## 3. Detail Hasil Masing-Masing Algoritma

### 3.1. Greedy (4 Varian)
Setiap varian diukur sebanyak **5 kali x 1.000 iterasi** (ditambah 1 kali eksekusi terpisah untuk `tracemalloc`).
- `Greedy-Score`: memilih skor $S_j$ tertinggi.
- `Greedy-Time`: memilih rasio skor per menit $S_j / (t_{ij} + c_j)$ tertinggi.
- `Greedy-Cost`: memilih rasio skor per Rupiah $S_j / \text{VC}_{ij}$ tertinggi.
- `Greedy-Combined`: **kombinasi efisiensi waktu dan biaya sekaligus** yang dinormalisasi terhadap batas masing-masing, yaitu $S_j / \left((t_{ij} + c_j)/T_{\max} + \text{VC}_{ij}/B_{\max}\right)$.

1. **Greedy-Score**
   - **Metrik**: 4 POI | $Z_1 = 375.72$ (Gap `41.42%`) | $Z_2 = \text{Rp }90.000$ | $Z_3 = 273.72$ m | `75` evaluasi
   - **Performa**: Median `0.03892 ms` (`0.0389-0.0394 ms`), Memori `1.32 KB`
   - **Rute**: `[0, 17, 1, 11, 16, 0]`
     `Stasiun Solo Balapan -> Pasar Gede Hardjonagoro -> Pura Mangkunegaran -> Masjid Raya Sheikh Zayed -> Benteng Vastenburg -> Stasiun Solo Balapan`

2. **Greedy-Time**
   - **Metrik**: 5 POI | $Z_1 = 465.36$ (Gap `27.45%`) | $Z_2 = \text{Rp }98.000$ | $Z_3 = 305.99$ m | `87` evaluasi
   - **Performa**: Median `0.04989 ms` (`0.0492-0.0521 ms`), Memori `1.80 KB`
   - **Rute**: `[0, 16, 17, 12, 11, 6, 0]`
     `Stasiun Solo Balapan -> Benteng Vastenburg -> Pasar Gede Hardjonagoro -> Keraton Kasunanan Surakarta Hadiningrat -> Masjid Raya Sheikh Zayed -> Museum Private Tumurun -> Stasiun Solo Balapan`

3. **Greedy-Cost**
   - **Metrik**: 7 POI | $Z_1 = 641.42$ (Gap `0.00%`) | $Z_2 = \text{Rp }88.000$ | $Z_3 = 435.21$ m (`+9.24 m`) | `108` evaluasi
   - **Performa**: Median `0.06087 ms` (`0.0608-0.0619 ms`), Memori `1.86 KB`
   - **Rute**: `[0, 17, 11, 16, 6, 15, 7, 4, 0]`
     `Stasiun Solo Balapan -> Pasar Gede Hardjonagoro -> Masjid Raya Sheikh Zayed -> Benteng Vastenburg -> Museum Private Tumurun -> Kampung Batik Kauman -> Monumen Pers Nasional -> Museum Lokananta -> Stasiun Solo Balapan`

4. **Greedy-Combined**
   - **Metrik**: 7 POI | $Z_1 = 640.16$ (Gap `0.20%`) | $Z_2 = \text{Rp }89.500$ | $Z_3 = 431.89$ m | `108` evaluasi
   - **Performa**: Median `0.06866 ms` (`0.0684-0.0704 ms`), Memori `1.88 KB`
   - **Rute**: `[0, 16, 17, 11, 6, 7, 4, 13, 0]`
     `Stasiun Solo Balapan -> Benteng Vastenburg -> Pasar Gede Hardjonagoro -> Masjid Raya Sheikh Zayed -> Museum Private Tumurun -> Monumen Pers Nasional -> Museum Lokananta -> Pasar Antik Triwindu -> Stasiun Solo Balapan`

---

### 3.2. Held-Karp (Dynamic Programming + Bitmask dengan *Pareto Frontier*)
- **Status**: `optimal` (Valid Eq. 11-15: `OK`)
- **Metrik**: 7 POI | $Z_1 = 641.42$ | $Z_2 = \text{Rp }88.000$ | $Z_3 = 425.97$ m (`20.97` m perjalanan + `405.00` m kunjungan)
- **Performa (`5` pengukuran x `1` iterasi + `tracemalloc` terpisah)**:
  - Median: `300.54 ms` (`296.25-307.66 ms`)
  - Memori Puncak: `8,739.40 KB` (`8.53 MB`)
- **Beban Kerja Algoritma (DP — Independen Perangkat)**:
  - Total state terbentuk (layer 0-7): `29,717`
  - Percobaan perluasan transisi (`attempted_extensions`): `439,824`
  - Label diterima termasuk penggantian: `71,068`
  - Maksimum label Pareto per state: `6`
  - Puncak label pada dua layer bersebelahan: `22,023`
- **Rute Optimal**: `[0, 11, 4, 6, 15, 17, 16, 7, 0]`
  `Stasiun Solo Balapan -> Masjid Raya Sheikh Zayed -> Museum Lokananta -> Museum Private Tumurun -> Kampung Batik Kauman -> Pasar Gede Hardjonagoro -> Benteng Vastenburg -> Monumen Pers Nasional -> Stasiun Solo Balapan`

---

### 3.3. Brute Force (DFS + Pemangkasan Eq. 16)
- **Status**: `OK` (Optimal)
- **Metrik**: 7 POI | $Z_1 = 641.42$ | $Z_2 = \text{Rp }88.000$ | $Z_3 = 425.97$ m
- **Performa (`3` pengukuran x `1` iterasi + `tracemalloc` terpisah)**:
  - Median: `15,010.97 ms` (`15,009.41-15,052.22 ms`)
  - Memori Puncak: `3.55 KB`
- **Beban Kerja Algoritma (DFS — Independen Perangkat)**:
  - Rute parsial dievaluasi: `3,537,883`
  - Pemeriksaan kelayakan Eq. 16: `36,945,711`
- **Rute Optimal**: `[0, 11, 4, 6, 15, 17, 16, 7, 0]` (identik 100% dengan Held-Karp)

---

## 4. Ringkasan Temuan Utama (Bahan *Discussion*)
1. **Validitas Solusi Optimal & Kekokohan *Tie-Breaker***: **Held-Karp** dan **Brute Force** menghasilkan rute global optimal yang 100% identik (`[0, 11, 4, 6, 15, 17, 16, 7, 0]`, $Z_1 = 641.42$, $Z_2 = \text{Rp }88.000$, $Z_3 = 425.97$ m). Dari seluruh $7! = 5.040$ permutasi himpunan 7 POI optimal, rute ini mendominasi secara bersamaan pada biaya terendah maupun waktu tersingkat.
2. ***Space-Time Trade-off* Algoritma Eksak**: **Held-Karp** **49,9x lebih cepat** dibandingkan **Brute Force** (`300.54 ms` vs `15,010.97 ms`), tetapi membutuhkan memori puncak **~2.462x lebih besar** (`8,739.40 KB` vs `3.55 KB`) untuk menyimpan tabel state bitmask dan *Pareto frontier*.
3. **Sensitivitas Heuristik & Sifat *Myopic* Greedy**:
   - Seluruh varian Greedy sangat cepat (`< 0.07 ms`) dan irit memori (`< 2 KB`).
   - Pemilihan fungsi heuristik sangat krusial: `Greedy-Cost` mencapai Gap $Z_1 = 0.00\%$ karena biaya menjadi kendala paling ketat (*binding constraint*), namun urutannya masih lebih lama `9.24` menit dibanding solusi eksak akibat sifat *myopic* dalam *sequencing* spasial. Sementara itu, `Greedy-Score` (`41.42%`) dan `Greedy-Time` (`27.45%`) terjebak pada POI ber-HTM tinggi di awal sehingga hanya mengunjungi 4-5 POI.
4. **Struktur Biaya & Waktu pada Data Solo**: Sebanyak `88%` anggaran (`Rp 88.000` dari `Rp 100.000`) terserap oleh tarif dasar ojol Zona I (`Rp 11.000 x 8` segmen), sedangkan `95.1%` total waktu (`405.00` m dari `425.97` m) dialokasikan untuk durasi kunjungan di dalam POI (waktu tempuh ojol hanya `20.97` m / `4.9%`).

---

## 5. Daftar Berkas Hasil di `result/`
- `result/ringkasan_hasil_480menit_100ribu.md` - Laporan lengkap & tabel komparasi *journal-ready*
- `result/greedy_480_100000.txt` - Log benchmark mentah 4 varian Greedy
- `result/held_karp_benchmark_480_100000.txt` - Log benchmark Held-Karp (5x median + `tracemalloc`)
- `result/held_karp_480_100000.json` - Output JSON lengkap solver Held-Karp (rincian per-leg & SHA-256 input)
- `result/brute_force_480_100000.txt` - Log benchmark mentah Brute Force
---

## 6. Visualisasi Hasil (Siap Pakai untuk Artikel Jurnal IMRAD)
Seluruh grafik tersedia dalam format **PNG 300 DPI** (untuk Microsoft Word / Google Docs) di folder `result/figures/`:

1. **Perbandingan Skor ($Z_1$) dan *Optimality Gap***:
   ![Perbandingan Skor dan Optimality Gap](./figures/fig1_perbandingan_skor_gap.png)
   - Berkas: `result/figures/fig1_perbandingan_skor_gap.png`
2. **Analisis *Space-Time Trade-off* (Waktu Eksekusi vs Memori Puncak, skala log)**:
   ![Analisis Space-Time Trade-off](./figures/fig2_spacetime_tradeoff.png)
   - Berkas: `result/figures/fig2_spacetime_tradeoff.png`
3. **Perbandingan Pola Spasial Rute Optimal Eksak vs `Greedy-Cost` di Kota Surakarta**:
   ![Perbandingan Pola Spasial Rute](./figures/fig3_perbandingan_rute_spasial.png)
   - Berkas: `result/figures/fig3_perbandingan_rute_spasial.png`