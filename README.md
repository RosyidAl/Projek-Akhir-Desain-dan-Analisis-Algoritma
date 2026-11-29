# Final Project DAA — Rute Wisata Solo (MCOP)

Repositori tugas akhir mata kuliah **Desain dan Analisis Algoritma (DAA)**.  
Studi kasus: mencari rute wisata siang 1 hari di Kota Solo dengan model **Multi-Constrained Orienteering Problem (MCOP)** menggunakan transportasi ojol sepeda motor.

---

## 📌 Ringkasan Masalah (Singkat & Jelas)

* **Titik Awal & Akhir (Depot)**: Stasiun Solo Balapan (`Node 0`).
* **Kandidat Wisata**: 17 POI wisata siang di Solo (`Node 1–17`).
* **Batasan (Constraints)**:
  1. **Waktu Maksimal ($T_{\max}$)**: 480 menit (8 jam, jam 08.00–16.00).
  2. **Biaya Maksimal ($B_{\max}$)**: Rp100.000 (gabungan ongkos ojol + tiket masuk HTM).
* **Target Optimasi**:
  1. Utama: **Maksimalkan total skor daya tarik ($Z_1$)**.
  2. Sekunder (jika skor seri): Minimalkan total biaya ($Z_2$), lalu minimalkan total waktu ($Z_3$).

---

## 👥 Tiga Pendekatan Algoritma yang Dibandingkan

1. **Greedy (4 Varian)**:
   * `Greedy-Score`: Pilih tempat dengan skor tertinggi.
   * `Greedy-Time`: Pilih skor per menit tambahan terbaik.
   * `Greedy-Cost`: Pilih skor per Rupiah biaya terbaik.
   * `Greedy-Combined`: Seimbang antara efisiensi waktu dan biaya.
2. **Held-Karp (Dynamic Programming + Bitmask)**: Solusi optimal eksak menggunakan pemangkasan dominasi Pareto.
3. **Brute Force (DFS Pruning)**: Penelusuran seluruh kemungkinan rute layak untuk pembuktian solusi optimal.

> **Aturan Kode**: Dibuat dalam **Python murni** (tanpa dependensi eksternal/optimizer) agar pengukuran performa transparan dan adil saat diuji di kontainer Linux LXC yang sama.

---

## 🚀 Panduan Cepat untuk Anggota Tim

### 1. Di Mana Draf Laporan?
Baca bab metodologi lengkap yang sudah disesuaikan dengan template jurnal Polinema (JIP) di:
📄 **[`reports/draft_bab2_metode.md`](./reports/draft_bab2_metode.md)**

### 2. Di Mana Data yang Dipakai?
Semua data siap pakai ada di folder **`data/`**:
* `ttdp_nodes.csv`: Data 18 titik (depot + 17 POI) beserta skor, HTM, dan durasi kunjungan.
* `ttdp_distance_matrix_km.csv`: Matriks jarak antar-titik (km).
* `ttdp_duration_matrix_min.csv`: Matriks waktu tempuh antar-titik (menit).
* `ttdp_visit_cost_matrix_idr.csv`: Matriks biaya perpindahan (ongkos ojol + HTM tujuan).

### 3. Cara Menjalankan Kode Algoritma
Pastikan berada di root direktori project, lalu jalankan:

```bash
# Menjalankan benchmark 4 varian Greedy
python src/algorithm/greedy/run_greedy.py
```

---

## 📁 Struktur Direktori

```text
├── data/          # Matriks jarak, waktu tempuh, biaya, dan tabel POI
├── docs/          # Catatan tahapan persiapan data & dasar matematika
├── references/    # Regulasi resmi (Kepmenhub tarif ojol) & paper rujukan
├── reports/       # Draf naskah laporan Bab 2 & template jurnal JIP
└── src/
    ├── core/      # Loader dataset & validator kelayakan rute
    ├── data_prep/ # Skrip pembuatan skor AHP-SAW & verifikasi dataset
    └── algorithm/ # Implementasi algoritma (greedy, dp, brute force)
```
