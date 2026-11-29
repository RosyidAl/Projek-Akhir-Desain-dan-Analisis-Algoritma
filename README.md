# Final Project DAA — Tourist Trip Design Problem (TTDP) Kota Solo

Repositori ini berisi dataset, landasan regulasi, skrip pengolahan data, dan dokumentasi perumusan masalah **Multi-Constrained Orienteering Problem (MCOP)** untuk perencanaan rute wisata siang 1 hari (*solo trip*) di Kota Solo menggunakan transportasi ojek online sepeda motor.

---

## Panduan Urutan Baca Dokumentasi (untuk Anggota Tim)

Mulai baca berurutan dari folder `docs/`:
1. [docs/tahap_1_kurasi_dataset_poi.md](./docs/tahap_1_kurasi_dataset_poi.md) — Penyaringan 17 POI wisata siang, titik awal/akhir Stasiun Solo Balapan, HTM resmi, dan durasi kunjungan tiap tempat.
2. [docs/tahap_2_graf_jarak_dan_waktu.md](./docs/tahap_2_graf_jarak_dan_waktu.md) — Matriks jarak & waktu tempuh jalan raya OSRM, pemilihan satu moda konsisten (ojol motor), dan asumsi waktu tempuh.
3. [docs/tahap_3_skor_poi_ahp_saw.md](./docs/tahap_3_skor_poi_ahp_saw.md) — Perhitungan skor daya tarik tempat wisata (`skor_poi`) menggunakan AHP dan SAW.
4. [docs/tahap_4_biaya_kunjungan_ojol.md](./docs/tahap_4_biaya_kunjungan_ojol.md) — Perhitungan ongkos ojol (Kepmenhub KP 667/2022 + Perpres 27/2026) dan total *Visit Cost*.
5. [docs/tahap_5_perumusan_masalah_ttdp.md](./docs/tahap_5_perumusan_masalah_ttdp.md) — Bentuk akhir model matematika, tujuan optimasi, syarat kelayakan rute, dan batasan masalah.

---

## Struktur Folder

- `data/`
  - `ttdp_nodes.csv`: Tabel utama 18 titik (`0` = Stasiun Solo Balapan, `1..17` = 17 POI) lengkap dengan koordinat, HTM, durasi kunjungan, `skor_poi`, dan tautan sumber.
  - `ttdp_edges.csv`: Daftar 306 jalur perpindahan berarah antar-titik beserta jarak, waktu tempuh, ongkos ojol, HTM tujuan, dan *Visit Cost*.
  - `ttdp_distance_matrix_km.csv`: Matriks jarak jalan raya $18 \times 18$ (km).
  - `ttdp_duration_matrix_min.csv`: Matriks waktu tempuh berkendara $18 \times 18$ (menit).
  - `ttdp_accom_cost_matrix_idr.csv`: Matriks ongkos ojol $18 \times 18$ (Rupiah).
  - `ttdp_visit_cost_matrix_idr.csv`: Matriks total biaya langkah $\text{Ongkos Ojol} + \text{HTM}$ $18 \times 18$ (Rupiah).
  - `ahp_saw_detail.csv`: Rincian nilai normalisasi dan peringkat `skor_poi` ke-17 POI.
  - `dataset.csv` & `wisata_solo.csv`: Data mentah awal dari Dinas Pariwisata Kota Surakarta sebelum penyaringan.
- `references/`: Dokumen regulasi resmi tarif ojol (Kepmenhub KP 667/2022, KP 1001/2022, Perpres 27/2026) dan literatur kajian TTDP.
- `src/`
  - `data_prep/`: Skrip pengolahan dan verifikasi dataset (`compute_poi_scores.py`, `verify_ttdp_dataset.py`).
  - `core/`: Loader data MCOP, validator kelayakan rute, dan utilitas benchmark (Python murni).
  - `algorithm/greedy/`: Implementasi 4 varian algoritma Greedy (`by_score`, `by_time`, `by_cost`, `by_combined`).
