# Tahap 3: Perhitungan Skor Daya Tarik Tempat Wisata (`skor_poi`)

File hasil tahap ini: kolom `skor_poi` pada [ttdp_nodes.csv](../data/ttdp_nodes.csv) dan rincian perhitungan pada [ahp_saw_detail.csv](../data/ahp_saw_detail.csv) (dihasilkan oleh [compute_poi_scores.py](../src/data_prep/compute_poi_scores.py)).

---

## 1. Pemilihan Kriteria Penilaian Daya Tarik

Dalam *Orienteering Problem*, setiap tempat wisata membutuhkan nilai skor ($S_i$) untuk mengukur seberapa layak tempat tersebut dikunjungi.

### Keputusan Kriteria yang Dipakai dan Ditolak
1. **Memakai Ulasan Google Maps, Bukan Data Pengunjung Dinas Pariwisata:**
   Laporan pengunjung tahunan di [dataset.csv](../data/dataset.csv) tidak memuat 6 destinasi tambahan (seperti *Keraton Kasunanan*, *Pasar Gede*, *Benteng Vastenburg*, *Pasar Triwindu*, *Kauman*, dan *Laweyan*). Agar ke-17 tempat diukur dengan alat ukur yang sama, kualitas diwakili oleh **Rating Google Maps ($R_i$)** dan tingkat kepopuleran diwakili oleh **Jumlah Ulasan Google Maps ($U_i$)**.
2. **Mengeluarkan Harga Tiket Masuk (HTM) dari Rumus Skor:**
   Pada percobaan awal, HTM sempat dimasukkan sebagai pengurang skor. Akibatnya muncul masalah **hukuman ganda (*double-counting*)**: tempat terkenal yang berbayar (seperti *Pura Mangkunegaran* dan *Solo Safari*) skornya jatuh ke papan bawah padahal nanti harga tiketnya sudah memotong anggaran uang saku ($B_{\max}$). Selain itu, peringkat 1–8 otomatis dikuasai tempat gratis. Karena biaya sudah dihitung penuh di kendala anggaran, `skor_poi` dimurnikan hanya mengukur **daya tarik tempat wisata** dari 2 kriteria:
   - **Kriteria 1 — Rating Google Maps ($R_i \in [1,0\text{ s.d. }5,0]$):** semakin tinggi semakin baik.
   - **Kriteria 2 — Jumlah Ulasan Google Maps ($U_i$):** semakin banyak semakin populer.

---

## 2. Peredaman Ketimpangan Jumlah Ulasan dengan Logaritma

Jumlah ulasan antar-tempat sangat timpang: terendah **303 ulasan** (*Kampung Batik Laweyan*) dan tertinggi **25.004 ulasan** (*Pasar Gede*, yang juga ramai dikunjungi warga lokal harian). Jika dibagi langsung tanpa pengolahan, nilai popularitas tempat ber-ulasan ratusan akan mendekati nol ($303 / 25.004 = 0,012$).

Untuk menjaga perbandingan tetap proporsional, jumlah ulasan ditransformasi menggunakan logaritma natural:
$$U'_i = \ln(1 + U_i)$$
Dengan cara ini, $\ln(1 + 303) = 5,717$ tetap memiliki bobot yang wajar dibanding $\ln(1 + 25.004) = 10,127$.

---

## 3. Penentuan Bobot dengan AHP (Saaty, 1980)

Kualitas kepuasan pengunjung (**Rating**) dinilai sedikit lebih penting ($2$ banding $1$) daripada sekadar keramaian (**Popularitas Ulasan**), karena pasar umum bisa memiliki ulasan sangat banyak meski ratingnya lebih rendah dari museum/keraton.

Matriks perbandingan berpasangan $2 \times 2$:
$$A = \begin{bmatrix} 1 & 2 \\ 1/2 & 1 \end{bmatrix}$$

Hasil perhitungan bobot:
- **Bobot Rating ($w_1$):** $2/3 \approx \mathbf{0,6667}$ (`66,67%`)
- **Bobot Popularitas ($w_2$):** $1/3 \approx \mathbf{0,3333}$ (`33,33%`)
- **Uji Konsistensi:** $\lambda_{\max} = 2,0000$, $CI = 0,0000$, $CR = 0,0000 < 0,10$ (konsisten sempurna).

---

## 4. Penyatuan Skor Skala 0–100 dengan SAW

Menggunakan metode *Simple Additive Weighting* (Fishburn, 1967; Hwang & Yoon, 1981), kedua kriteria diubah ke skala $[0, 1]$:
1. **Normalisasi Rating:** dibagi batas maksimum skala bintang Google Maps ($5,0$) agar nilai tiap tempat bersifat tetap:
   $$r_{i1} = \frac{R_i}{5,0}$$
2. **Normalisasi Popularitas:** dibagi nilai logaritma ulasan tertinggi di dataset ($U_{\max} = 25.004$):
   $$r_{i2} = \frac{\ln(1 + U_i)}{\ln(1 + 25.004)}$$

Rumus skor akhir tiap tempat wisata ($S_i$, dibulatkan 2 angka di belakang koma; untuk Stasiun Solo Balapan $S_0 = 0$):
$$S_i = 100 \times \left(\frac{2}{3} r_{i1} + \frac{1}{3} r_{i2}\right)$$

### Hasil Peringkat `skor_poi` 17 POI (Detail di [ahp_saw_detail.csv](../data/ahp_saw_detail.csv))

| Rank | ID | Nama Tempat | Rating ($R_i$) | Ulasan ($U_i$) | `skor_poi` ($S_i$) |
|---:|---:|---|---:|---:|---:|
| 1 | 17 | Pasar Gede Hardjonagoro | 4,6 | 25.004 | **94,67** |
| 2 | 1 | Pura Mangkunegaran | 4,8 | 10.870 | **94,59** |
| 3 | 11 | Masjid Raya Sheikh Zeyed | 4,7 | 16.100 | **94,55** |
| 4 | 12 | Keraton Kasunanan Surakarta Hadiningrat | 4,6 | 17.037 | **93,40** |
| 5 | 16 | Benteng Vastenburg | 4,5 | 16.227 | **91,91** |
| 6 | 4 | Museum Lokananta | 4,8 | 3.986 | **91,29** |
| 7 | 6 | Museum Private Tumurun | 4,8 | 3.464 | **90,83** |
| 8 | 15 | Kampung Batik Kauman | 4,7 | 3.321 | **89,36** |
| 9 | 7 | Monumen Pers Nasional | 4,7 | 2.812 | **88,81** |
| 10 | 2 | Museum Keris | 4,7 | 2.664 | **88,63** |
| 11 | 5 | Musium Batik Danarhadi | 4,7 | 2.646 | **88,61** |
| 12 | 13 | Pasar Antik Triwindu | 4,6 | 3.401 | **88,10** |
| 13 | 10 | Taman Balekambang | 4,5 | 4.420 | **87,63** |
| 14 | 9 | Solo Safari | 4,1 | 21.512 | **87,50** |
| 15 | 3 | Museum Radya Pustaka | 4,6 | 1.364 | **85,09** |
| 16 | 8 | Heritage Batik Keris | 4,6 | 382 | **80,91** |
| 17 | 14 | Kampung Batik Laweyan | 4,6 | 303 | **80,15** |

---

## Referensi Tahap 3
1. Saaty, T. L. (1980). *The Analytic Hierarchy Process: Planning, Priority Setting, Resource Allocation*. McGraw-Hill.
2. Fishburn, P. C. (1967). Additive Utilities with Incomplete Product Sets: Application to Priorities and Assignments. *Operations Research*, 15(3), 537–542.
3. Hwang, C. L., & Yoon, K. (1981). *Multiple Attribute Decision Making: Methods and Applications*. Springer-Verlag.
