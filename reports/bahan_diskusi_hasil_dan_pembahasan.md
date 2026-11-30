# Bahan Diskusi dan Pembahasan (Bab 3 / *Results & Discussion* — Format IMRAD)

> Dokumen ini merangkum poin-poin pembahasan ilmiah, keterbatasan (*limitations*), serta pengembangan lanjutan (*future work*) untuk artikel jurnal berformat **IMRAD** (template JIP Polinema), berdasarkan hasil pengujian final pada skenario **$T_{\max} = 480$ menit**, **$B_{\max} = \text{Rp }100.000$**, dan **$n = 17$ POI** (data lengkap & grafik di folder `result/`).

**Rekomendasi Judul Artikel (10 kata):**
> *Perbandingan Greedy, Brute Force, dan Held-Karp pada MCOP Wisata Surakarta*

---

## 1. Poin Kunci Pembahasan (*Discussion*)

### 1.1. Validitas Solusi Global Optimal dan Kekokohan *Tie-Breaker*
- **Temuan:** Kedua algoritma eksak (**Held-Karp** dan **Brute Force**) menghasilkan rute optimal yang 100% identik:
  `[0, 11, 4, 6, 15, 17, 16, 7, 0]` (`Stasiun Solo Balapan -> Masjid Raya Sheikh Zayed -> Museum Lokananta -> Museum Private Tumurun -> Kampung Batik Kauman -> Pasar Gede Hardjonagoro -> Benteng Vastenburg -> Monumen Pers Nasional -> Stasiun Solo Balapan`), dengan **$Z_1^* = 641{,}42$**, **$Z_2 = \text{Rp }88.000$**, dan **$Z_3 = 425{,}97$ menit** (`7 POI`).
- **Makna Ilmiah:** Kesesuaian identik antara penelusuran menyeluruh (DFS Pruning) dan pemrograman dinamis berbasis dominasi Pareto (Held-Karp) memvalidasi secara empiris bahwa eliminasi dominasi Pareto $(b_1 \le b_2 \wedge t_1 \le t_2)$ tidak membuang solusi global optimal.
- **Kekokohan *Tie-Breaker*:** Evaluasi menyeluruh terhadap seluruh $7! = 5.040$ permutasi himpunan 7 POI optimal menunjukkan bahwa rute `[0, 11, 4, 6, 15, 17, 16, 7, 0]` **mendominasi secara simultan pada biaya terendah (`Rp 88.000`) sekaligus waktu tersingkat (`425,97` menit)**. Artinya, solusi optimal bersifat kokoh (*robust*): pembalikan urutan aturan pemecah seri antara biaya dan waktu ($\min Z_2 \to \min Z_3$ maupun $\min Z_3 \to \min Z_2$) tetap menghasilkan rute yang sama persis.

---

### 1.2. Pengaruh *Binding Constraint* terhadap Kinerja Heuristik Greedy
- **Temuan** (rujuk `result/figures/fig1_perbandingan_skor_gap.png`):
  - `Greedy-Score`: $Z_1 = 375{,}72$ (**Gap `41,42%`**, 4 POI, `Rp 90.000`, `273,72 m`)
  - `Greedy-Time`: $Z_1 = 465{,}36$ (**Gap `27,45%`**, 5 POI, `Rp 98.000`, `305,99 m`)
  - `Greedy-Combined` *(Gabungan Waktu & Biaya)*: $Z_1 = 640{,}16$ (**Gap `0,20%`**, 7 POI, `Rp 89.500`, `431,89 m`)
  - `Greedy-Cost`: $Z_1 = 641{,}42$ (**Gap `0,00%`**, 7 POI, `Rp 88.000`, `435,21 m`)
- **Analisis Penyebab:** `Greedy-Score` dan `Greedy-Time` gagal mencapai kapasitas maksimal karena memilih POI ber-HTM mahal di langkah awal (`Pura Mangkunegaran` Rp 35.000 pada `Greedy-Score`; `Keraton Kasunanan` Rp 30.000 pada `Greedy-Time`). Akibatnya, anggaran habis ketika sisa waktu masih longgar (`174–206` menit belum terpakai). Sebaliknya, `Greedy-Cost` (rasio skor per Rupiah) dan `Greedy-Combined` (**kombinasi efisiensi waktu dan biaya ternormalisasi**: $S_j / ((t_{ij}+c_j)/T_{\max} + \text{VC}_{ij}/B_{\max})$) mampu menjaga sisa anggaran sehingga berhasil menjangkau 7 POI.
- **Implikasi DAA:** Kinerja algoritma Greedy pada MCOP sangat sensitif terhadap **kesesuaian fungsi seleksi dengan kendala paling ketat (*binding constraint*)**. Pada skenario anggaran ketat (`Rp 100.000`), heuristik rasio efisiensi biaya ($S_j / \text{VC}_{ij}$) unggul jauh atas heuristik berbasis skor mentah atau waktu. Meskipun `Greedy-Cost` mencapai Gap $Z_1 = 0{,}00\%$, kepastian bahwa `641,42` merupakan batas maksimum tetap hanya dapat dibuktikan oleh algoritma eksak (Held-Karp / Brute Force).

---

### 1.3. Sifat *Myopic* (Rabun Jauh) Greedy dalam *Sequencing* Spasial
- **Temuan** (rujuk `result/figures/fig3_perbandingan_rute_spasial.png`): Meskipun `Greedy-Cost` memilih **7 POI yang persis sama** dengan Held-Karp dan Brute Force serta menghabiskan biaya identik (`Rp 88.000`), total waktunya lebih lambat **`9,24` menit** (`435,21 m` vs `425,97 m`).
- **Analisis Spasial:** Peta perbandingan menunjukkan bahwa rute optimal eksak membentuk lintasan melingkar searah tanpa bolak-balik. Sebaliknya, karena `Greedy-Cost` mengambil keputusan secara lokal langkah demi langkah (*myopic*) tanpa melihat topologi global, rutenya melakukan *backtracking* vertikal di sisi timur kota (`Stasiun Solo Balapan -> Pasar Gede -> Masjid Raya Sheikh Zayed -> Benteng Vastenburg`), padahal Pasar Gede (ID 17) dan Benteng Vastenburg (ID 16) hanya terpisah `< 1` menit.
- **Implikasi DAA:** Ini mengonfirmasi keterbatasan klasik heuristik konstruktif pada masalah perutean (OP/TTDP): pemilihan himpunan simpul yang tepat belum otomatis menghasilkan pengurutan rute (*sequencing*) yang optimal tanpa optimasi global atau pasca-proses pencarian lokal (*local search*, seperti *2-opt*).

---

### 1.4. *Space-Time Trade-off* Antar-Tiga Paradigma Algoritma
- **Temuan** (rujuk `result/figures/fig2_spacetime_tradeoff.png`):
  - **Greedy (4 varian):** Median `0,0389–0,0687 ms` (`75–108` evaluasi), memori puncak `1,32–1,88 KB` — tercepat dan paling ringan, tetapi tanpa jaminan optimalitas.
  - **Held-Karp (DP Bitmask + Pareto):** Median **`300,54 ms`** (`296,25–307,66 ms`; `29.717` state, `439.824` transisi, puncak `22.023` label pada dua layer aktif), memori puncak **`8.739,40 KB` (`8,53 MB`)** — optimal terjamin.
  - **Brute Force (DFS Pruning):** Median **`15.010,97 ms`** (`15.009,41–15.052,22 ms`; `3.537.883` rute parsial, `36.945.711` cek Eq. 16), memori puncak **`3,55 KB`** — optimal terjamin.
- **Makna Ilmiah:** Terjadi *space-time trade-off* yang sangat kontras antara kedua algoritma eksak:
  - **Held-Karp `49,9x` lebih cepat** daripada Brute Force berkat penghindaran komputasi ulang sub-masalah $(M, i)$ dan pemangkasan dominasi Pareto.
  - Sebaliknya, **Held-Karp mengonsumsi memori puncak `~2.462x` lebih besar** daripada Brute Force karena harus menyimpan puluhan ribu label *Pareto frontier* pada dua layer DP bersebelahan, sedangkan Brute Force berbasis DFS hanya menyimpan satu lintasan aktif pada tumpukan rekursi ($O(n)$).
  - Untuk skala $n = 17$ pada kontainer terbatas (2 vCPU, 2 GiB RAM), Held-Karp merupakan titik keseimbangan terbaik (sub-detik dengan jaminan optimal), sedangkan Greedy cocok untuk aplikasi *real-time* berskala besar yang mentoleransi celah optimalitas.

---

### 1.5. Karakteristik Domain: Efek Tarif Dasar Ojol Zona I dan Proporsi Waktu Kunjungan
- **Dominasi Biaya Transportasi Dasar (*Flat-Rate Effect*):** Karena Kota Surakarta relatif kompak, hampir seluruh segmen perpindahan antar-POI berada pada jarak $\le 4$ km sehingga dikenai tarif minimum Zona I sebesar `Rp 11.000/segmen`. Untuk 7 POI (`8` segmen termasuk pulang ke depot), ongkos ojol saja menghabiskan **`Rp 88.000` (88% dari $B_{\max}$)**, menyisakan hanya `Rp 12.000` untuk HTM. Inilah alasan struktural mengapa seluruh 7 POI pada rute optimal merupakan destinasi tanpa HTM (`Rp 0`), bukan karena destinasi berbayar memiliki skor rendah.
- **Dominasi Durasi Singgah atas Waktu Tempuh:** Pada rute optimal (`425,97` menit), total waktu perjalanan ojol hanya **`20,97` menit (`4,9%`)**, sedangkan **`405,00` menit (`95,1%`)** terserap oleh durasi kunjungan di dalam POI ($c_i = 45\text{–}90$ menit). Hal ini menjelaskan mengapa kapasitas kunjungan harian mentok pada 7 POI terutama akibat akumulasi durasi singgah, bukan lamanya perjalanan antar-titik.

---

### 1.6. Pengaruh Rentang Skor AHP-SAW yang Rapat pada Fungsi Tujuan Aditif
- **Pengamatan Data:** Ke-17 kandidat POI merupakan destinasi unggulan Kota Surakarta dengan rating Google Maps tinggi (`4,1–4,8`), sehingga skor daya tarik $S_i$ berada pada rentang sempit **`80,15–94,67`**.
- **Dampak Matematis:** Pada fungsi tujuan aditif ($\max \sum S_i y_i$), penambahan 1 POI baru (minimal `+80,15` poin) selalu jauh melampaui selisih skor kualitas antar-POI (maksimal `+14,52` poin). Akibatnya, model secara alami memprioritaskan pemaksimalan jumlah kunjungan yang layak (7 POI gratis) ketimbang mengorbankan jumlah POI demi mengunjungi lebih sedikit destinasi berbayar ikonik.

---

## 2. Keterbatasan Penelitian (*Limitations*) & Pengembangan Lanjutan (*Future Work*)

Bagian ini penting dicantumkan secara transparan pada akhir **Discussion / Conclusion** di artikel IMRAD:

1. **Absennya Jendela Waktu Eksplisit (*Time Windows*):**
   Model dirumuskan sebagai MCOP (tanpa jendela waktu per POI) dengan $T_{\max} = 480$ menit merujuk pada rentang siang 08.00–16.00. Jika rute optimal `[0, 11, 4, 6, 15, 17, 16, 7, 0]` disimulasikan berangkat tepat pukul **08.00**, wisatawan tiba di **Museum Lokananta** (urutan ke-2) pukul `09.08`, padahal jam buka resminya pukul `10.00` (juga terdapat 3 POI di dataset yang tutup sebelum 16.00, termasuk Monumen Pers Nasional pukul `15.30`). Oleh karena itu, perluasan model ke **MCOPTW (*with Time Windows*)** dan slot reservasi sesi menjadi prioritas utama penelitian lanjutan.
2. **Pembobotan AHP Berbasis *Judgment* Peneliti (2 Kriteria):**
   Rasio 2:1 antara rating dan jumlah ulasan ditetapkan berdasarkan preferensi peneliti dengan dua kriteria (sehingga $CR = 0$ terpenuhi otomatis pada matriks $2 \times 2$). Penelitian lanjutan dapat mengkalibrasi bobot menggunakan survei preferensi wisatawan dengan kriteria tambahan (misalnya kategori minat budaya/kuliner/religi) serta menguji sensitivitas bobot.
3. **Asumsi Deterministik dan Moda Tunggal:**
   Model menggunakan satu moda (ojol) dengan waktu tempuh OSRM kondisi lalu lintas normal, tanpa waktu tunggu penjemputan, fluktuasi kemacetan, jeda makan siang, maupun opsi berjalan kaki untuk POI yang berjarak sangat dekat (seperti Pasar Gede–Benteng Vastenburg). Pengembangan ke **multimodal & stokastik** akan meningkatkan realisme operasional.
4. **Skenario Tunggal dan Batas Skalabilitas Eksak ($n = 17$):**
   Pengujian difokuskan pada satu skenario anggaran ketat (`480 menit`, `Rp 100.000`, $n = 17$). Untuk penelitian lanjutan, dapat dilakukan uji sensitivitas terhadap variasi $T_{\max}$ dan $B_{\max}$ serta perbandingan dengan metaheuristik (*Iterated Local Search, Ant Colony Optimization, Genetic Algorithm*) atau *hybrid* **Greedy + *2-opt*** untuk skala graf yang lebih besar ($n > 20$) di mana algoritma eksak mengalami ledakan waktu/memori.
