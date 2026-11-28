# Tahap 5: Perumusan Masalah Akhir TTDP Kota Solo

Dokumen ini merangkum bentuk akhir permasalahan yang diselesaikan oleh algoritma berdasarkan hasil Tahap 1 sampai Tahap 4.

---

## 1. Jenis Masalah dalam Literatur Ilmiah

Dalam ilmu optimasi rute, *Orienteering Problem* (OP) adalah masalah memilih sebagian titik terbaik sekaligus mengatur urutan kunjungannya agar nilai kepuasan maksimal sebelum batas waktu habis (Vansteenwegen dkk., 2011).

Berdasarkan pengelompokan kajian literatur **Ruiz-Meza & Montoya-Torres (2022)** serta **Gavalas dkk. (2014)**, masalah perjalanan wisata Kota Solo ini termasuk jenis:
- **Multi-Constrained Orienteering Problem (MCOP):** perluasan OP karena dibatasi oleh **dua sumber daya sekaligus**, yaitu total durasi waktu ($T_{\max}$) dan total anggaran uang ($B_{\max}$).
- **Satu Tur / Satu Hari (*Single-Tour*):** merencanakan 1 rute perjalanan siang hari yang berangkat dan pulang di titik yang sama (**Stasiun Solo Balapan**).
- **Satu Moda Kendaraan (*Unimodal*) & Pasti (*Deterministic*):** seluruh perpindahan menggunakan ojol motor dengan nilai jarak, waktu tempuh, durasi singgah, dan biaya yang pasti.
- **Tanpa Jendela Jam per Tempat (*Without Time Windows*):** kolom `jam_buka` dan `jam_tutup` hanya dipakai di Tahap 1 untuk memastikan ke-17 tempat buka di siang hari; di dalam algoritma, pengecekan waktu murni menggunakan total durasi perjalanan $T_{\max}$.

---

## 2. Notasi Data dan Variabel Keputusan

### Data Masukan (Diketahui dari CSV)
- $V = \{0, 1, \dots, 17\}$: himpunan lokasi (`0` = Stasiun Solo Balapan, `1..17` = 17 tempat wisata).
- $S_i$: skor daya tarik tempat wisata $i$ (`skor_poi`, dengan $S_0 = 0$).
- $c_i$: durasi kunjungan di tempat $i$ dalam menit (`durasi_kunjungan_menit`, dengan $c_0 = 0$).
- $H_i$: harga tiket masuk tempat $i$ dalam Rupiah (`htm_idr`, dengan $H_0 = 0$).
- $t_{ij}$: waktu tempuh ojol dari titik $i$ ke titik $j$ (menit).
- $C(d_{ij})$: ongkos ojol dari titik $i$ ke titik $j$ (Rupiah).
- $\text{VisitCost}_{ij} = C(d_{ij}) + H_j$: total biaya melangkah dari titik $i$ ke titik $j$ (Rupiah).
- $T_{\max}$ dan $B_{\max}$: batas waktu harian (menit) dan batas anggaran uang (Rupiah) milik wisatawan.

### Variabel yang Dicari Algoritma
1. **$y_i \in \{0, 1\}$** (untuk $i = 1..17$): bernilai `1` jika tempat wisata $i$ dikunjungi, `0` jika dilewati.
2. **$x_{ij} \in \{0, 1\}$** (untuk $i \neq j$): bernilai `1` jika wisatawan bergerak langsung dari titik $i$ ke titik $j$, `0` jika tidak.
3. **$u_i \in \{2, \dots, 18\}$** (untuk $i = 1..17$): nomor urut kunjungan tempat $i$ di dalam rute.

---

## 3. Tujuan Optimasi (Cara Menentukan Rute Terbaik)

Mengikuti bentuk standar *Orienteering Problem* (Vansteenwegen dkk., 2011; Ruiz-Meza & Montoya-Torres, 2022), tujuan utamanya adalah mengumpulkan **total skor daya tarik tempat wisata setinggi mungkin**:

1. **Tujuan Utama — Maksimalkan Total Skor Daya Tarik POI:**
   $$\max Z_1 = \sum_{i=1}^{17} S_i \cdot y_i$$
2. **Pemecah Seri (*Tie-Breaker*) Urutan Rute** *(jika ada dua urutan rute yang mengunjungi kumpulan tempat yang sama persis sehingga total skornya seri, pilih urutan dengan pengeluaran paling hemat, lalu total waktu paling singkat)*:
   $$\min Z_2 = \sum_{i=0}^{17} \sum_{\substack{j=0 \\ j \neq i}}^{17} \text{VisitCost}_{ij} \cdot x_{ij}, \quad \text{lalu} \quad \min Z_3 = \sum_{i=0}^{17} \sum_{\substack{j=0 \\ j \neq i}}^{17} t_{ij} \cdot x_{ij} + \sum_{i=1}^{17} c_i \cdot y_i$$

---

## 4. Syarat Kelayakan Rute (*Constraints*)

Sebuah rute dinyatakan sah apabila memenuhi 5 aturan berikut:

1. **Wajib Berangkat dari dan Pulang ke Stasiun Solo Balapan (`id = 0`):**
   $$\sum_{j=1}^{17} x_{0j} = \sum_{i=1}^{17} x_{i0} = 1$$
2. **Rute Nyambung & Tiap Tempat Maksimal Dikunjungi 1 Kali:**
   $$\sum_{\substack{i=0 \\ i \neq k}}^{17} x_{ik} = \sum_{\substack{j=0 \\ j \neq k}}^{17} x_{kj} = y_k, \quad \forall k \in \{1, \dots, 17\}$$
   *Maksudnya:* Jika tempat $k$ dikunjungi ($y_k = 1$), wajib ada tepat 1 jalur masuk ke $k$ dan 1 jalur keluar dari $k$ (wisatawan tidak bisa berhenti menggantung di tengah jalan atau mengunjungi tempat yang sama dua kali). Jika tidak dikunjungi ($y_k = 0$), tidak ada jalur masuk maupun keluar.
3. **Larangan Lingkaran Terpisah (*Subtour Elimination* — Miller, Tucker, & Zemlin, 1960):**
   $$2 \le u_i \le 18 \quad \text{dan} \quad u_i - u_j + 1 \le 17 \cdot (1 - x_{ij}), \quad \forall i, j \in \{1, \dots, 17\},\ i \neq j$$
   *Maksudnya:* Aturan nomor 2 saja belum cukup karena komputer masih bisa membuat dua lingkaran terpisah (misal `Stasiun -> Zayed -> Stasiun` ditambah lingkaran terputus `Pasar Gede <-> Vastenburg`). Rumus ini memaksa nomor urut tujuan selalu naik ($u_j \ge u_i + 1$) setiap kali berpindah antar-tempat wisata, sehingga lingkaran tertutup yang tidak kembali ke Stasiun mustahil terbentuk.
4. **Total Waktu Tidak Melebihi Batas $T_{\max}$:**
   $$\sum_{i=0}^{17} \sum_{\substack{j=0 \\ j \neq i}}^{17} t_{ij} \cdot x_{ij} + \sum_{i=1}^{17} c_i \cdot y_i \le T_{\max}$$
5. **Total Biaya Tidak Melebihi Anggaran $B_{\max}$:**
   $$\sum_{i=0}^{17} \sum_{\substack{j=0 \\ j \neq i}}^{17} C(d_{ij}) \cdot x_{ij} + \sum_{i=1}^{17} H_i \cdot y_i \le B_{\max}$$

### Aturan Praktis Saat Menyusun Rute Langkah demi Langkah (*Lookahead Pulang*)
Saat wisatawan sedang berada di titik $i$ dengan waktu terpakai $T_{\text{now}}$ dan uang terpakai $B_{\text{now}}$, ia hanya boleh lanjut ke tempat wisata $j$ jika setelah selesai mengunjungi $j$ sisa waktu dan uangnya **masih cukup untuk naik ojol pulang ke Stasiun Solo Balapan (`id = 0`)**:
$$T_{\text{now}} + t_{ij} + c_j + t_{j0} \le T_{\max} \quad \text{dan} \quad B_{\text{now}} + \text{VisitCost}_{ij} + C(d_{j0}) \le B_{\max}$$

---

## 5. Ringkasan Batasan Masalah (*Scope Limitations*)

1. Perjalanan dilakukan oleh 1 orang (*solo traveler*) pada hari operasional penuh (**Selasa, Rabu, Kamis, Sabtu, atau Minggu** di luar libur nasional) sehingga seluruh 17 tempat berstatus buka (menghindari jadwal tutup museum pada hari Senin dan tutupnya Keraton Kasunanan pada hari Jumat).
2. Seluruh perpindahan menggunakan ojol motor pada kondisi lalu lintas normal tanpa menghitung fluktuasi macet, cuaca hujan, ataupun waktu tunggu pengemudi.
3. Anggaran $B_{\max}$ khusus membatasi biaya wajib perjalanan dan tiket masuk; pengeluaran pribadi opsional (makan siang atau belanja oleh-oleh batik) berada di luar model.

---

## Referensi Tahap 5
1. Vansteenwegen, P., Souffriau, W., & Van Oudheusden, D. (2011). The orienteering problem: A survey. *European Journal of Operational Research*, 209(1), 1–10. https://doi.org/10.1016/j.ejor.2010.03.045
2. Gavalas, D., Konstantopoulos, C., Mastakas, K., & Pantziou, G. (2014). A survey on algorithmic approaches for solving tourist trip design problems. *Journal of Heuristics*, 20(3), 291–328. https://doi.org/10.1007/s10732-014-9242-5
3. Ruiz-Meza, J., & Montoya-Torres, J. R. (2022). A systematic literature review for the tourist trip design problem: Extensions, solution techniques and future research lines. *Operations Research Perspectives*, 9, 100228. https://doi.org/10.1016/j.orp.2022.100228
4. Miller, C. E., Tucker, A. W., & Zemlin, R. A. (1960). Integer programming formulation of traveling salesman problems. *Journal of the ACM*, 7(4), 326–329. https://doi.org/10.1145/321043.321046
