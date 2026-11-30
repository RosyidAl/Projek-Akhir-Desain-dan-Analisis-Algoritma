# 2. Metode

> Draf Bab 2 mengikuti aturan template JIP (Jurnal Informatika Polinema): penomoran bab angka Arab, sitasi APA (Nama, Tahun), nomor persamaan rata kanan, keterangan tabel di atas tabel, keterangan gambar di bawah gambar (8 pt, rata tengah). Seluruh spesifikasi lingkungan pengujian pada kontainer Linux LXC telah terisi lengkap.

Penelitian ini membandingkan tiga pendekatan algoritma, yaitu Greedy (empat varian fungsi seleksi), Brute Force, dan Held-Karp, untuk menyusun rute wisata siang satu hari di Kota Surakarta. Permasalahan dimodelkan sebagai *Multi-Constrained Orienteering Problem* (MCOP). Tahapan penelitian ditunjukkan pada Gambar 1, meliputi kurasi data titik wisata, pembentukan graf jarak dan waktu tempuh, penghitungan skor daya tarik, penghitungan biaya perjalanan, perumusan model MCOP, penetapan parameter skenario, implementasi ketiga algoritma dalam bahasa Python tanpa pustaka eksternal, serta pengujian dan evaluasi pada satu lingkungan eksekusi yang sama.

```mermaid
flowchart TD
    A["Data kunjungan ODTW Dinas Pariwisata Surakarta"] --> B["Kurasi POI wisata siang (17 POI + 1 depot)"]
    B --> C["Graf berarah jarak dan waktu tempuh (OSRM, 306 busur)"]
    B --> D["Skor daya tarik POI (AHP-SAW)"]
    C --> E["Ongkos ojol dan Visit Cost (KP 667/2022, Perpres 27/2026)"]
    C --> F["Perumusan model MCOP"]
    D --> F
    E --> F
    F --> G["Penetapan parameter skenario (T_max = 480 mnt, B_max = Rp100.000)"]
    G --> H["Implementasi Greedy (4 varian), Brute Force, dan Held-Karp (Python)"]
    H --> I["Pengujian pada satu kontainer Linux LXC dan evaluasi"]
```

*Gambar 1. Diagram alur penelitian*

## 2.1 Subjek Penelitian dan Sumber Data

Subjek penelitian adalah 17 objek wisata siang (*point of interest*, POI) di Kota Surakarta dan satu titik awal sekaligus titik akhir (depot), yaitu Stasiun Solo Balapan. Stasiun ini dipilih karena merupakan pintu kedatangan utama wisatawan luar kota yang bepergian sendiri dengan kereta api tanpa kendaraan pribadi.

Data awal berasal dari laporan Data Kunjungan Obyek Daya Tarik Wisata (ODTW) Dinas Pariwisata Kota Surakarta yang memuat 17 entri. Enam entri dikeluarkan karena bukan wisata siang harian, yaitu empat pertunjukan malam atau sore terjadwal (Wayang Orang Sriwedari, Kethoprak Balekambang, Sendratari Ramayana Balekambang, dan Atraksi Prajurit Kasunanan) serta dua festival tahunan (Solo Menari dan Solo Keroncong Festival). Sebelas POI yang tersisa dilengkapi enam destinasi wisata siang utama yang belum tercakup, yaitu Keraton Kasunanan Surakarta, Pasar Antik Triwindu, Kampung Batik Laweyan, Kampung Batik Kauman, Benteng Vastenburg, dan Pasar Gede Hardjonagoro. Seluruh 17 POI dipertahankan sebagai kandidat agar pemilihan destinasi sepenuhnya dilakukan oleh algoritma.

Setiap POI dilengkapi harga tiket masuk (HTM) reguler wisatawan domestik dewasa, durasi kunjungan, rating dan jumlah ulasan Google Maps, serta koordinat lokasi. Durasi kunjungan diambil dari aturan sesi resmi pengelola bila tersedia. Bila sumber hanya mencantumkan rentang waktu, durasi diambil dari batas bawah rentang, mengikuti penggunaan rata-rata waktu kunjungan wajar pada TTDP (Souffriau et al., 2008; Brilhante et al., 2015; Lim et al., 2018). Ringkasan data ke-17 POI disajikan pada Tabel 1.

*Tabel 1. Data 17 POI wisata siang Kota Surakarta*

| ID | Nama POI | HTM (Rp) | Durasi (menit) | Skor $S_i$ |
|---:|---|---:|---:|---:|
| 1 | Pura Mangkunegaran | 35.000 | 90 | 94,59 |
| 2 | Museum Keris | 10.000 | 60 | 88,63 |
| 3 | Museum Radya Pustaka | 10.000 | 60 | 85,09 |
| 4 | Museum Lokananta | 0 | 60 | 91,29 |
| 5 | Museum Batik Danar Hadi | 40.000 | 90 | 88,61 |
| 6 | Museum Private Tumurun | 0 | 60 | 90,83 |
| 7 | Monumen Pers Nasional | 0 | 60 | 88,81 |
| 8 | Heritage Batik Keris | 0 | 60 | 80,91 |
| 9 | Solo Safari | 49.500 | 180 | 87,50 |
| 10 | Taman Balekambang | 5.000 | 60 | 87,63 |
| 11 | Masjid Raya Sheikh Zayed | 0 | 60 | 94,55 |
| 12 | Keraton Kasunanan Surakarta | 30.000 | 60 | 93,40 |
| 13 | Pasar Antik Triwindu | 0 | 60 | 88,10 |
| 14 | Kampung Batik Laweyan | 0 | 90 | 80,15 |
| 15 | Kampung Batik Kauman | 0 | 60 | 89,36 |
| 16 | Benteng Vastenburg | 0 | 45 | 91,91 |
| 17 | Pasar Gede Hardjonagoro | 0 | 60 | 94,67 |

## 2.2 Pembentukan Graf Jarak dan Waktu Tempuh

Jaringan perjalanan dimodelkan sebagai graf berarah lengkap $G = (V, A)$ dengan $V = \{0, 1, \dots, 17\}$, simpul 0 sebagai depot, dan $|A| = 18 \times 17 = 306$ busur. Jarak jalan raya $d_{ij}$ (km) dan waktu tempuh $t_{ij}$ (menit) setiap busur diambil menggunakan *Open Source Routing Machine* (OSRM) berbasis peta OpenStreetMap (Luxen & Vetter, 2011). Jarak garis lurus tidak dipakai karena banyak ruas jalan di Kota Surakarta berlaku satu arah sehingga $d_{ij} \neq d_{ji}$. Sebagai contoh, jarak dari Museum Radya Pustaka ke Museum Batik Danar Hadi adalah 0,299 km, sedangkan arah sebaliknya 1,302 km.

Seluruh perpindahan diasumsikan menggunakan ojek daring sepeda motor (ojol) sebagai moda tunggal. Pilihan satu moda mengikuti mayoritas studi TTDP, yaitu 84,06% studi menurut kajian Ruiz-Meza dan Montoya-Torres (2022). Waktu tempuh diasumsikan pada kondisi lalu lintas normal tanpa waktu tunggu penjemputan.

## 2.3 Penghitungan Skor Daya Tarik POI

Skor daya tarik $S_i$ dihitung dari dua kriteria, yaitu rating Google Maps $R_i$ dan jumlah ulasan $U_i$. HTM tidak dimasukkan ke dalam skor karena biaya sudah dibatasi pada kendala anggaran, sehingga memasukkannya akan menghukum POI berbayar dua kali. Jumlah ulasan berkisar antara 303 hingga 25.004, sehingga ketimpangannya diredam dengan transformasi logaritma natural pada Persamaan (1).

$$U'_i = \ln(1 + U_i) \tag{1}$$

Bobot kriteria ditetapkan dengan *Analytic Hierarchy Process* (AHP) (Saaty, 1980) berdasarkan asumsi preferensi peneliti bahwa kualitas (rating) dinilai dua kali lebih penting daripada popularitas (jumlah ulasan). Matriks perbandingan berpasangan $\begin{bmatrix} 1 & 2 \\ 1/2 & 1 \end{bmatrix}$ menghasilkan bobot $w_1 = 2/3$ dan $w_2 = 1/3$; karena hanya terdiri atas dua kriteria, rasio konsistensi terpenuhi secara otomatis ($CR = 0$). Kedua kriteria dinormalisasi melalui Persamaan (2) dan (3), lalu digabung menggunakan *Simple Additive Weighting* (SAW) (Fishburn, 1967; Hwang & Yoon, 1981) pada Persamaan (4). Skor depot ditetapkan $S_0 = 0$.

$$r_{i1} = \frac{R_i}{5{,}0} \tag{2}$$

$$r_{i2} = \frac{\ln(1 + U_i)}{\ln(1 + U_{\max})}, \quad U_{\max} = 25.004 \tag{3}$$

$$S_i = 100 \left( \tfrac{2}{3} r_{i1} + \tfrac{1}{3} r_{i2} \right) \tag{4}$$

## 2.4 Penghitungan Biaya Perjalanan

Ongkos ojol diturunkan dari Keputusan Menteri Perhubungan Nomor KP 667 Tahun 2022 beserta perubahannya pada KP 1001 Tahun 2022. Kota Surakarta termasuk Zona I, dan penelitian ini memakai batas atas tarif, yaitu Rp10.000 untuk 4 km pertama serta Rp2.500 per km berikutnya, sebagai pendapatan pengemudi pada Persamaan (5).

$$C_{\text{p}}(d_{ij}) = \begin{cases} 10.000, & 0 < d_{ij} \le 4 \\ 10.000 + 2.500\,(d_{ij} - 4), & d_{ij} > 4 \end{cases} \tag{5}$$

Peraturan Presiden Nomor 27 Tahun 2026 Pasal 12 membatasi biaya layanan aplikasi paling banyak 8% dari total tagihan. Pada batas atas tersebut, ongkos yang dibayar penumpang dihitung dengan Persamaan (6), dibulatkan ke kelipatan Rp500 terdekat.

$$C(d_{ij}) = \text{round}_{500}\left( \frac{C_{\text{p}}(d_{ij})}{0{,}92} \right) \tag{6}$$

Total biaya satu langkah perpindahan (*Visit Cost*) dari $i$ ke $j$ adalah ongkos ojol ditambah HTM tujuan, seperti pada Persamaan (7), dengan $H_0 = 0$. Penggabungan ini diperlukan karena 10 dari 17 POI tidak memungut HTM. Tanpa ongkos ojol, rute yang hanya berisi POI gratis tercatat Rp0 sehingga kendala anggaran tidak pernah membatasi rute.

$$\text{VC}_{ij} = C(d_{ij}) + H_j \tag{7}$$

## 2.5 Perumusan Model MCOP

Masalah dirumuskan sebagai *Orienteering Problem* (Vansteenwegen et al., 2011) dengan dua kendala sumber daya, yaitu waktu dan biaya, sehingga termasuk MCOP menurut klasifikasi Gavalas et al. (2014) serta Ruiz-Meza dan Montoya-Torres (2022). Model bersifat satu rute, satu moda, deterministik, dan tanpa jendela waktu per POI. Variabel keputusannya adalah $y_i \in \{0,1\}$ yang bernilai 1 bila POI $i$ dikunjungi, $x_{ij} \in \{0,1\}$ yang bernilai 1 bila wisatawan berpindah langsung dari $i$ ke $j$, serta $u_i$ sebagai nomor urut kunjungan POI $i$. Durasi kunjungan dinotasikan $c_i$ dan HTM dinotasikan $H_i$.

Model ini dirumuskan sebagai *single-objective* MCOP dengan tujuan utama memaksimalkan total skor daya tarik pada Persamaan (8). Karena total skor $Z_1$ hanya bergantung pada himpunan POI yang dipilih dan dapat dicapai oleh banyak urutan rute berbeda, ditetapkan aturan pemecah seri (*tie-breaking rule*) leksikografis agar solusi bersifat deterministik dan tidak memutar: apabila terdapat rute dengan $Z_1$ sama, dipilih rute dengan total biaya terkecil (Persamaan 9) sesuai skenario anggaran terbatas, kemudian total waktu terkecil (Persamaan 10) (Vansteenwegen et al., 2011; Gavalas et al., 2014).

$$\max Z_1 = \sum_{i=1}^{17} S_i\, y_i \tag{8}$$

$$\min Z_2 = \sum_{i \in V} \sum_{j \in V, j \neq i} \text{VC}_{ij}\, x_{ij} \tag{9}$$

$$\min Z_3 = \sum_{i \in V} \sum_{j \in V, j \neq i} t_{ij}\, x_{ij} + \sum_{i=1}^{17} c_i\, y_i \tag{10}$$

Rute wajib berangkat dari dan kembali ke depot (Persamaan 11), setiap POI yang dikunjungi memiliki tepat satu busur masuk dan satu busur keluar (Persamaan 12), dan tidak boleh terbentuk sub-rute yang terpisah dari depot. Larangan sub-rute dirumuskan dengan kendala Miller-Tucker-Zemlin (Miller et al., 1960) pada Persamaan (13). Total waktu dan total biaya dibatasi oleh Persamaan (14) dan (15).

$$\sum_{j=1}^{17} x_{0j} = \sum_{i=1}^{17} x_{i0} = 1 \tag{11}$$

$$\sum_{i \in V, i \neq k} x_{ik} = \sum_{j \in V, j \neq k} x_{kj} = y_k, \quad \forall k \in \{1, \dots, 17\} \tag{12}$$

$$u_i - u_j + 1 \le 17\,(1 - x_{ij}), \quad 2 \le u_i \le 18, \quad \forall i \neq j \in \{1, \dots, 17\} \tag{13}$$

$$\sum_{i \in V} \sum_{j \in V, j \neq i} t_{ij}\, x_{ij} + \sum_{i=1}^{17} c_i\, y_i \le T_{\max} \tag{14}$$

$$\sum_{i \in V} \sum_{j \in V, j \neq i} C(d_{ij})\, x_{ij} + \sum_{i=1}^{17} H_i\, y_i \le B_{\max} \tag{15}$$

Ketika rute disusun langkah demi langkah, perpindahan dari titik $i$ (dengan waktu terpakai $T_{\text{now}}$ dan biaya terpakai $B_{\text{now}}$) ke POI $j$ hanya diizinkan bila sisa waktu dan anggaran masih mencukupi untuk pulang ke depot, sesuai Persamaan (16).

$$T_{\text{now}} + t_{ij} + c_j + t_{j0} \le T_{\max} \;\wedge\; B_{\text{now}} + \text{VC}_{ij} + C(d_{j0}) \le B_{\max} \tag{16}$$

Pemeriksaan ini tidak membuang rute layak mana pun. Menyisipkan POI tambahan $k$ sebelum kembali ke depot selalu menambah waktu paling sedikit $c_k \ge 45$ menit (sedangkan waktu pulang langsung paling lama 6,98 menit) dan menambah biaya paling sedikit dua tarif ojol minimum sebesar Rp22.000 (sedangkan ongkos pulang langsung paling mahal Rp15.000).

## 2.6 Penetapan Parameter Skenario

Pada model OP, $T_{\max}$ dan $B_{\max}$ merupakan parameter masukan yang ditetapkan sesuai skenario perjalanan (Ruiz-Meza & Montoya-Torres, 2022). Penelitian ini menetapkan $T_{\max} = 480$ menit dan $B_{\max} = \text{Rp}100.000$, sebagaimana dirangkum pada Tabel 2.

*Tabel 2. Parameter skenario pengujian*

| Parameter | Nilai | Dasar Penetapan |
|---|---|---|
| $T_{\max}$ | 480 menit (8 jam) | Rentang wisata siang pukul 08.00 hingga 16.00 mengikuti jam operasional ke-17 POI |
| $B_{\max}$ | Rp100.000 | Asumsi skenario anggaran terbatas di bawah biaya rute optimal tanpa batas anggaran (Rp153.000) |
| Hari kunjungan | Selasa, Rabu, Kamis, Sabtu, atau Minggu | Menghindari hari tutup museum (Senin) dan Keraton Kasunanan (Jumat) |

Pemilihan $T_{\max} = 480$ menit merujuk pada jam operasional POI di Tabel 1, di mana beberapa destinasi buka pukul 08.00 dan 8 dari 17 POI (termasuk sebagian besar museum) tutup paling lambat pukul 16.00. Sementara itu, $B_{\max} = \text{Rp}100.000$ ditetapkan sebagai skenario anggaran terbatas agar kedua kendala sama-sama aktif. Tanpa batas anggaran, rute optimal pada $T_{\max} = 480$ menit menghabiskan Rp153.000. Batas Rp100.000 memaksa algoritma menukar sebagian POI berbayar dengan POI gratis, sehingga karakteristik *multi-constrained* benar-benar teruji. Anggaran ini hanya membatasi biaya wajib transportasi ojol dan HTM; pengeluaran pribadi seperti makan dan belanja berada di luar model.

## 2.7 Perancangan dan Implementasi Algoritma

Ketiga algoritma diimplementasikan dalam bahasa pemrograman **Python** murni tanpa pustaka optimasi maupun komputasi eksternal (hanya memakai pustaka standar `csv`, `decimal`, `statistics`, `time`, dan `tracemalloc`) agar logika algoritma dan kompleksitasnya dapat dibandingkan secara transparan. Seluruh perhitungan skor daya tarik, waktu tempuh, cek kelayakan, dan perbandingan seri menggunakan aritmetika bilangan bulat berskala eksak (*exact scaled integer*) berbasis `Decimal` untuk menghindari galat pembulatan *floating-point*. Seluruh algoritma membaca masukan yang sama, yaitu tabel simpul, matriks waktu tempuh, matriks ongkos ojol, dan matriks *Visit Cost*.

1. **Brute Force.** Algoritma ini menelusuri seluruh urutan kunjungan yang layak secara *depth-first* mulai dari depot. Pada setiap simpul, ekspansi ke POI belum dikunjungi hanya dilakukan bila memenuhi Persamaan (16). Setiap rute parsial yang lolos segera dievaluasi sebagai rute lengkap dengan menambahkan langkah pulang ke depot, lalu rute terbaik dipilih berdasarkan prioritas Persamaan (8), (9), dan (10). Tanpa pemangkasan kelayakan, ruang permutasi mencapai $\sum_{k=0}^{17} \frac{17!}{(17-k)!} \approx 9{,}67 \times 10^{14}$ urutan dengan kompleksitas kasus terburuk $O(n!)$. Karena Persamaan (16) tidak membuang solusi layak, hasil Brute Force dijamin optimal.

2. **Held-Karp (*Dynamic Programming* dengan *Bitmask*).** Pendekatan pemrograman dinamis Held dan Karp (1962) diadaptasi untuk MCOP dengan state $(M, i)$, di mana $M \subseteq \{1, \dots, 17\}$ adalah himpunan POI yang telah dikunjungi dalam representasi *bitmask* dan $i \in M$ adalah POI terakhir. Karena terdapat dua sumber daya (waktu dan biaya), satu state $(M, i)$ tidak cukup menyimpan satu nilai minimum saja. Sebagai gantinya, setiap state menyimpan himpunan pasangan $(b, t)$ yang tidak saling mendominasi (*Pareto frontier*): pasangan $(b_2, t_2)$ dibuang bila pada state yang sama terdapat $(b_1, t_1)$ dengan $b_1 \le b_2$ dan $t_1 \le t_2$. Karena total skor $Z_1(M)$ hanya bergantung pada himpunan $M$, pemangkasan dominasi tetap menjaga optimalitas global sekaligus memenuhi prioritas Persamaan (9) dan (10). Transisi dari $(M, i)$ ke $(M \cup \{j\}, j)$ dipangkas menggunakan batas bawah biaya dan waktu kepulangan terpendek menuju depot (sejalan dengan Persamaan 16), dengan jumlah state maksimal $O(n \cdot 2^n)$ dikalikan ukuran *Pareto frontier* per state.

3. **Greedy (Empat Varian Fungsi Seleksi).** Algoritma ini membangun rute secara bertahap dari depot dengan memilih satu POI pada setiap langkah tanpa meninjau ulang keputusan sebelumnya. Kandidat pada setiap langkah dibatasi pada POI yang belum dikunjungi dan memenuhi Persamaan (16). Karena kinerja Greedy sangat bergantung pada fungsi seleksinya, pengujian dilakukan pada empat varian kriteria yang mewakili spektrum tujuan dan kendala MCOP, sebagaimana dirangkum pada Tabel 3. Proses berhenti dan rute kembali ke depot apabila tidak ada lagi kandidat yang memenuhi Persamaan (16), dengan kompleksitas waktu $O(n^2)$ untuk setiap varian.

*Tabel 3. Empat varian fungsi seleksi algoritma Greedy*

| Varian | Fungsi Seleksi $f(i, j)$ | Fokus Heuristik |
|---|---|---|
| Greedy-Score | $S_j$ | Memaksimalkan skor daya tarik langsung tanpa menimbang sumber daya |
| Greedy-Time | $S_j / (t_{ij} + c_j)$ | Memaksimalkan skor per menit tambahan waktu perjalanan dan kunjungan |
| Greedy-Cost | $S_j / \text{VC}_{ij}$ | Memaksimalkan skor per Rupiah biaya perpindahan dan tiket masuk |
| Greedy-Combined | $S_j / \left((t_{ij} + c_j)/T_{\max} + \text{VC}_{ij}/B_{\max}\right)$ | Memaksimalkan skor terhadap proporsi konsumsi waktu dan biaya sekaligus |

## 2.8 Lingkungan Pengujian dan Evaluasi

Meskipun ketiga algoritma dikembangkan secara terpisah oleh tiga anggota tim pada perangkat berbeda, seluruh pengujian resmi dilakukan pada **satu lingkungan kontainer Linux LXC** yang sama agar perbandingan waktu eksekusi bersifat adil (*apple-to-apple*). Mengikuti pedoman pelaporan eksperimen komputasi (Barr et al., 1995), perangkat keras dan lunak dicatat lengkap, yaitu **Python 3.13.3 pada sistem operasi Ubuntu 25.04 (kernel Linux 6.17.4-2-pve kontainer LXC Proxmox VE), prosesor Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz dengan alokasi 2 core aktif (vCPU), serta memori utama (RAM) berkapasitas 2,0 GiB (Swap 512 MiB)**, dan pengujian dijalankan pada kondisi mesin tenang tanpa beban komputasi lain di dalam kontainer.

Evaluasi mencakup dua aspek, yaitu kualitas solusi dan efisiensi komputasi:

1. **Kualitas Solusi.** Setiap algoritma (empat varian Greedy, Held-Karp, dan Brute Force) dicatat urutan rute, jumlah POI, total skor ($Z_1$), total biaya ($Z_2$), dan total waktu ($Z_3$). Hasil Held-Karp dan Brute Force dibandingkan untuk memverifikasi kesesuaian solusi optimal eksak ($Z_1^*$). Kualitas solusi masing-masing varian Greedy terhadap tujuan utama optimal ($Z_1^*$) diukur dengan selisih relatif (*optimality gap*) pada Persamaan (17); apabila suatu varian mencapai $\text{Gap} = 0\%$, evaluasi tetap dilanjutkan dengan membandingkan selisih biaya ($\Delta Z_2$) dan waktu ($\Delta Z_3$) untuk memeriksa kesesuaiannya terhadap aturan pemecah seri.

$$\text{Gap} = \frac{Z_1^* - Z_1^{\text{Greedy}}}{Z_1^*} \times 100\% \tag{17}$$

2. **Efisiensi Komputasi dan Validasi.** Karena ketiga algoritma bersifat deterministik, variasi waktu eksekusi antar-percobaan berasal dari gangguan sistem operasi yang cenderung menggeser distribusi waktu ke kanan (lebih lambat). Mengacu pada pedoman eksperimen algoritma (Johnson, 2002; McGeoch, 2012), waktu eksekusi diukur menggunakan `time.perf_counter()` dan dirangkum dengan nilai **median** (lebih tahan terhadap lonjakan sistem operasi dibanding rata-rata) beserta rentang minimum dan maksimum:
   - **Greedy (4 varian):** karena waktu eksekusi berada di bawah 1 milidetik, pengukuran menggunakan *timing loop* sebanyak 1.000 iterasi berturut-turut dibagi 1.000, lalu diambil median dari 5 pengukuran (McGeoch, 2012).
   - **Held-Karp:** dijalankan 5 kali dan diambil nilai mediannya.
   - **Brute Force:** dijalankan 1 kali penuh apabila durasi melebihi skala menit (atau 3 kali dengan nilai median bila selesai dalam hitungan detik).

   Sesuai praktik baik penelitian optimasi agar perbandingan tidak bergantung sepenuhnya pada spesifikasi mesin (Kendall et al., 2016), waktu eksekusi didampingi metrik beban kerja yang tidak bergantung pada spesifikasi perangkat (*machine-independent*), yaitu jumlah evaluasi kandidat pada Greedy, jumlah state dan transisi pada Held-Karp, serta jumlah rute parsial yang dievaluasi pada Brute Force. Penggunaan memori puncak dicatat melalui modul standar `tracemalloc`, dan seluruh rute keluaran diverifikasi ulang terhadap Persamaan (11) hingga (15) sebelum dianalisis.

---

## Daftar Pustaka yang Dirujuk di Bab 2

Barr, R. S., Golden, B. L., Kelly, J. P., Resende, M. G. C., & Stewart, W. R. (1995). Designing and reporting on computational experiments with heuristic methods. *Journal of Heuristics*, 1(1), 9-32.

Brilhante, I. R., Macedo, J. A., Nardini, F. M., Perego, R., & Renso, C. (2015). On planning sightseeing tours with TripBuilder. *Information Processing & Management*, 51(2), 1-15.

Fishburn, P. C. (1967). Additive utilities with incomplete product sets: Application to priorities and assignments. *Operations Research*, 15(3), 537-542.

Gavalas, D., Konstantopoulos, C., Mastakas, K., & Pantziou, G. (2014). A survey on algorithmic approaches for solving tourist trip design problems. *Journal of Heuristics*, 20(3), 291-328.

Held, M., & Karp, R. M. (1962). A dynamic programming approach to sequencing problems. *Journal of the Society for Industrial and Applied Mathematics*, 10(1), 196-210.

Hwang, C. L., & Yoon, K. (1981). *Multiple attribute decision making: Methods and applications*. Springer-Verlag.

Johnson, D. S. (2002). A theoretician's guide to the experimental analysis of algorithms. In M. H. Goldwasser, D. S. Johnson, & C. C. McGeoch (Eds.), *Data Structures, Near Neighbor Searches, and Methodology: Fifth and Sixth DIMACS Implementation Challenges* (Vol. 59, pp. 215-250). American Mathematical Society.

Kementerian Perhubungan Republik Indonesia. (2022). *Keputusan Menteri Perhubungan Nomor KP 667 Tahun 2022*.

Kementerian Perhubungan Republik Indonesia. (2022). *Keputusan Menteri Perhubungan Nomor KP 1001 Tahun 2022*.

Kendall, G., Bai, R., Blazewicz, J., De Causmaecker, P., Gendreau, M., John, R., Li, J., McCollum, B., Pesch, E., Qu, R., Sabar, N., Vanden Berghe, G., & Yee, A. (2016). Good laboratory practice for optimization research. *Journal of the Operational Research Society*, 67(4), 676-689.

Lim, K. H., Chan, J., Leckie, C., & Karunasekera, S. (2018). Personalized trip recommendation for tourists based on user interests, points of interest visit durations and visit recency. *Knowledge and Information Systems*, 54(2), 375-406.

Luxen, D., & Vetter, C. (2011). Real-time routing with OpenStreetMap data. *Proceedings of the 19th ACM SIGSPATIAL International Conference on Advances in Geographic Information Systems*, 513-516.

McGeoch, C. C. (2012). *A guide to experimental algorithmics*. Cambridge University Press.

Miller, C. E., Tucker, A. W., & Zemlin, R. A. (1960). Integer programming formulation of traveling salesman problems. *Journal of the ACM*, 7(4), 326-329.

Presiden Republik Indonesia. (2026). *Peraturan Presiden Nomor 27 Tahun 2026 tentang Pelindungan Ekosistem Transportasi Berbasis Platform Digital*.

Ruiz-Meza, J., & Montoya-Torres, J. R. (2022). A systematic literature review for the tourist trip design problem: Extensions, solution techniques and future research lines. *Operations Research Perspectives*, 9, 100228.

Saaty, T. L. (1980). *The analytic hierarchy process*. McGraw-Hill.

Souffriau, W., Vansteenwegen, P., Vertommen, J., Vanden Berghe, G., & Van Oudheusden, D. (2008). A personalized tourist trip design algorithm for mobile tourist guides. *Applied Artificial Intelligence*, 22(10), 964-985.

Vansteenwegen, P., Souffriau, W., & Van Oudheusden, D. (2011). The orienteering problem: A survey. *European Journal of Operational Research*, 209(1), 1-10.
