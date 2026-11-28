# Tahap 2: Pembuatan Graf Jalan Raya, Pemilihan Moda Ojol, dan Asumsi Waktu Tempuh

File hasil tahap ini: [ttdp_distance_matrix_km.csv](../data/ttdp_distance_matrix_km.csv), [ttdp_duration_matrix_min.csv](../data/ttdp_duration_matrix_min.csv), dan [ttdp_edges.csv](../data/ttdp_edges.csv).

---

## 1. Kenapa Memakai Jarak Jalan Raya (OSRM), Bukan Garis Lurus?

Jika jarak antar-tempat dihitung dengan rumus garis lurus di peta (*Haversine*), hasilnya tidak sesuai kondisi jalan Kota Solo yang memiliki banyak jalur satu arah (*one-way*).

Oleh karena itu, jarak ($d_{ij}$) dan waktu tempuh berkendara ($t_{ij}$) untuk seluruh $18 \times 17 = \mathbf{306\text{ jalur perpindahan}}$ diambil menggunakan mesin rute jalan raya **Open Source Routing Machine (OSRM)** berbasis peta OpenStreetMap.

**Bukti pengaruh jalur satu arah pada data kita:**
- Dari *Museum Radya Pustaka (`id=3`)* ke *Musium Batik Danarhadi (`id=5`)* (searah arus Jl. Slamet Riyadi): jarak jalan hanya **0,299 km** (`0,68 menit`).
- Sebaliknya dari *Danar Hadi (`id=5`)* ke *Radya Pustaka (`id=3`)* (melawan arus satu arah): kendaraan harus memutar sejauh **1,302 km** (`2,20 menit`).

Artinya, urutan kunjungan $A \to B$ dan $B \to A$ memiliki biaya waktu dan jarak yang berbeda (graf berarah tidak simetris).

---

## 2. Keputusan Moda Transportasi: Satu Moda Konsisten (Ojol Motor)

### Pilihan yang Ditimbang
1. **Bus Batik Solo Trans (BST):** Murah, tetapi tidak berhenti tepat di depan semua tempat wisata, mengharuskan jalan kaki ke halte, dan bergantung pada jadwal tunggu bus.
2. **Taksi Online (Mobil):** Sesuai jaringan jalan raya, tetapi kurang wajar bagi wisatawan tunggal (*solo traveler*) karena ongkos sekali jalan terlalu mahal dibanding harga tiket masuk wisata Solo, serta kurang lincah di gang kawasan batik (*Kauman* dan *Laweyan*).
3. **Campuran Jalan Kaki + Ojol (*Multimodal*):** Terlihat alami untuk jarak sangat dekat (misal *Mangkunegaran* ke *Pasar Triwindu* 279 meter), tetapi memiliki dua masalah:
   - **Jaringan jalan berbeda:** Pejalan kaki berjalan dua arah di trotoar (*Citywalk*), sedangkan motor mengikuti rambu satu arah jalan raya. Mencampur keduanya dengan batas angka potong (misal "di bawah 500 meter jalan kaki") adalah aturan karangan sendiri yang tidak punya dasar jurnal untuk ojol.
   - **Ledakan kerumitan jika dipilih bebas:** Jika di setiap langkah algoritma harus memilih moda kendaraan, jumlah kemungkinan rute membengkak ribuan kali lipat ($m^{k+1}$) dan mengaburkan fokus perbandingan algoritma *Greedy* vs *Brute Force*.
4. **Satu Moda Ojek Online Sepeda Motor / Ojol (*Unimodal*):** Wisatawan konsisten memesan ojol motor untuk setiap perpindahan antar-titik.

### Keputusan Akhir
Dipilih **Ojek Online Sepeda Motor (satu moda konsisten / *unimodal*)**. Keputusan ini sejalan dengan kajian literatur **Ruiz-Meza & Montoya-Torres (2022)** yang mencatat bahwa **84,06%** penelitian TTDP menggunakan satu moda transportasi yang seragam agar struktur graf tetap satu jaringan utuh, sementara hanya 15,94% yang menggunakan transportasi campuran (*multimodal*).

---

## 3. Asumsi Waktu Tempuh dan Waktu Tunggu Ojol

1. **Kesesuaian Kecepatan OSRM dengan Ojol Motor:**
    Seluruh 306 rute di dalam Kota Solo melewati jalan perkotaan non-tol, di mana sepeda motor mematuhi jalur satu arah yang sama dengan peta OSRM. Rata-rata jarak dari Stasiun Solo Balapan ke 17 POI adalah **2,69 km** dengan rata-rata waktu tempuh **3,98 menit** (kecepatan efektif sekitar **35–40 km/jam**), yang sesuai dengan kecepatan rata-rata sepeda motor di jalanan Kota Solo pada kondisi normal.
2. **Tanpa Tambahan Waktu Tunggu Penjemputan (*Pickup Time*):**
   Waktu tunggu pengemudi ojol datang menjemput tidak ditambahkan sebagai angka terpisah karena dua alasan:
   - Sifatnya acak di lapangan (bisa di bawah 1 menit di pusat kota atau lebih lama saat hujan) dan tidak memiliki angka baku di regulasi maupun jurnal deterministik. Menambahkan angka tebakan (misal +3 atau +5 menit) justru memasukkan asumsi tanpa referensi.
   - Secara praktis, wisatawan diasumsikan memesan ojol lewat ponsel menjelang selesai berkeliling (di penghujung waktu kunjungan $c_i$).
3. **Kondisi Lalu Lintas Normal (Statis):**
   Waktu tempuh $t_{ij}$ mengasumsikan arus jalan normal tanpa kemacetan mendadak atau hujan.

---

## Referensi Tahap 2
1. Luxen, D., & Vetter, C. (2011). Real-time routing with OpenStreetMap data (*Open Source Routing Machine / OSRM*). *Proceedings of the 19th ACM SIGSPATIAL International Conference on Advances in Geographic Information Systems*, 513–516. https://doi.org/10.1145/2093973.2094062
2. Ruiz-Meza, J., & Montoya-Torres, J. R. (2022). A systematic literature review for the tourist trip design problem: Extensions, solution techniques and future research lines. *Operations Research Perspectives*, 9, 100228. https://doi.org/10.1016/j.orp.2022.100228
