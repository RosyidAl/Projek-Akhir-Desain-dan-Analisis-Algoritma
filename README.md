# Final Project DAA — Optimasi Rute Wisata Surakarta (MCOP)

[![Python](https://img.shields.io/badge/Python-3.10%2B%20(Pure%20Stdlib)-3776AB?logo=python&logoColor=white)](#cara-menjalankan)
[![Model](https://img.shields.io/badge/Model-MCOP%20%2F%20TTDP-0F766E)](#garis-besar--objektif-utama)
[![Target Jurnal](https://img.shields.io/badge/Target%20Jurnal-JIP%20Polinema-1D4ED8)](https://jurnal.polinema.ac.id/index.php/jip/)

Repositori proyek akhir mata kuliah **Desain dan Analisis Algoritma (DAA)** Kelompok 2, Program Studi Informatika, Fakultas Teknologi Informasi dan Sains Data (FATISDA), Universitas Sebelas Maret (UNS).

> **Target Publikasi:** [Jurnal Informatika Polinema (JIP)](https://jurnal.polinema.ac.id/index.php/jip/) — ISSN: `2614-6371` | E-ISSN: `2407-070X`

---

## Garis Besar & Objektif Utama

Proyek ini memodelkan perencanaan rute wisata siang satu hari di Kota Surakarta sebagai **Multi-Constrained Orienteering Problem (MCOP)** dengan titik awal dan akhir di **Stasiun Solo Balapan** serta **17 kandidat POI** di bawah dua kendala utama: waktu maksimal ($T_{\max} = 480$ menit) dan anggaran maksimal ($B_{\max} = \text{Rp100.000}$).

**Objektif utama:**
Membandingkan kualitas solusi dan efisiensi komputasi antara pendekatan heuristik (**Greedy — 4 varian**) dan pendekatan eksak (**Held–Karp DP Bitmask + Pareto** serta **Brute Force DFS Pruning**) dalam Python murni pada lingkungan pengujian yang sama, untuk menentukan algoritma yang paling seimbang antara optimalitas rute dan biaya komputasi.

---

## Luaran Utama

| Luaran | Deskripsi | Tautan Langsung |
| :--- | :--- | :--- |
| **Artikel Ilmiah** | Naskah lengkap format JIP Polinema (IMRAD) | [`artikel/Artikel Kelompok 2 DAA.pdf`](./artikel/Artikel%20Kelompok%202%20DAA.pdf) |
| **Template Jurnal JIP** | Template resmi Jurnal Informatika Polinema (`.docx`) | [`artikel/template JIP (Jurnal Informatika Polinema).docx`](./artikel/template%20JIP%20%28Jurnal%20Informatika%20Polinema%29.docx) |
| **Slide Presentasi** | Materi presentasi akhir Kelompok 2 DAA | [`presentasi/PPT Kelompok 2 DAA.pdf`](./presentasi/PPT%20Kelompok%202%20DAA.pdf) |
| **Hasil Pengujian** | Ringkasan benchmark, log mentah, & grafik 300 DPI | [`hasil pengujian/ringkasan_hasil_480menit_100ribu.md`](./hasil%20pengujian/ringkasan_hasil_480menit_100ribu.md) · [`figures/`](./hasil%20pengujian/figures/) |
| **Jurnal Tujuan** | Laman resmi Jurnal Informatika Polinema (JIP) | [https://jurnal.polinema.ac.id/index.php/jip/](https://jurnal.polinema.ac.id/index.php/jip/) |

---

## Struktur Direktori

| Direktori | Deskripsi |
| :--- | :--- |
| [`artikel/`](./artikel/) | Naskah artikel ilmiah final ([`Artikel Kelompok 2 DAA.pdf`](./artikel/Artikel%20Kelompok%202%20DAA.pdf)) & template jurnal ([`template JIP (Jurnal Informatika Polinema).docx`](./artikel/template%20JIP%20%28Jurnal%20Informatika%20Polinema%29.docx)) |
| [`presentasi/`](./presentasi/) | Slide presentasi proyek akhir ([`PPT Kelompok 2 DAA.pdf`](./presentasi/PPT%20Kelompok%202%20DAA.pdf)) |
| [`hasil pengujian/`](./hasil%20pengujian/) | Ringkasan hasil, log benchmark, output JSON, dan grafik visualisasi ([`figures/`](./hasil%20pengujian/figures/)) |
| [`data/`](./data/) | Dataset 18 simpul (depot + 17 POI), matriks jarak/waktu OSRM, biaya, dan skor AHP–SAW |
| [`referensi/`](./referensi/) | Regulasi tarif ojek daring (Kepmenhub & Perpres) dan literatur rujukan |
| [`src/`](./src/) | Implementasi Python murni (`core/`, `data_prep/`, `algorithm/greedy/`, `algorithm/held-karp/`, `algorithm/brute_force/`) |

---

## Cara Menjalankan

Prasyarat: **Python 3.10+** (tanpa dependensi eksternal). Jalankan dari direktori root repositori:

```bash
# Greedy (4 varian)
python src/algorithm/greedy/run_greedy.py

# Held-Karp (DP Bitmask + Pareto)
python src/algorithm/held-karp/held_karp_mcop.py --data-dir data --budget 100000 --max-minutes 480

# Brute Force (DFS Pruning)
python src/algorithm/brute_force/run_brute_force.py
```

---

## Tim Penyusun (Kelompok 2)

| Nama | Email |
| :--- | :--- |
| **Rosyid Al Ansorri** | `rosyidalansorri@student.uns.ac.id` |
| **Muhammad Haidar Amru** | `haidaramru@student.uns.ac.id` |
| **Tunjung Irawan** | `tunjungirawan@student.uns.ac.id` |
