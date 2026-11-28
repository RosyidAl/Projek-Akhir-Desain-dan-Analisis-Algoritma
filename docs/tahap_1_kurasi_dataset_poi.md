# Tahap 1: Penyaringan Tempat Wisata, Titik Awal-Akhir, Tiket Masuk, dan Durasi Kunjungan

File hasil tahap ini: [ttdp_nodes.csv](../data/ttdp_nodes.csv) (berasal dari pengolahan [dataset.csv](../data/dataset.csv) dan [wisata_solo.csv](../data/wisata_solo.csv)).

---

## 1. Penyaringan Daftar Tempat Wisata (POI)

### Masalah pada Data Awal
Data awal dari laporan kunjungan Dinas Pariwisata Kota Surakarta ([dataset.csv](../data/dataset.csv) dan [wisata_solo.csv](../data/wisata_solo.csv)) memuat **17 entri**, tetapi isinya bercampur antara bangunan wisata permanen, pertunjukan malam, dan festival tahunan. Jika dipakai langsung untuk rute wisata siang 1 hari, muncul dua masalah:
1. Ada kegiatan yang hanya buka malam hari atau setahun sekali, sehingga mustahil dikunjungi pada siang hari biasa.
2. Beberapa tempat wisata siang paling terkenal di Kota Solo justru belum masuk di laporan tersebut.

### Keputusan Penyaringan
1. **Membuang 6 entri yang bukan wisata siang harian** dari [wisata_solo.csv](../data/wisata_solo.csv):
   - *Wayang Orang Sriwedari* (pertunjukan malam pukul 19.30–22.00 WIB).
   - *Kethoprak Balekambang* (pertunjukan Sabtu malam pukul 20.00–22.30 WIB, lokasi sama dengan Taman Balekambang).
   - *Sendratari Ramayana Balekambang* (pertunjukan malam purnama pukul 19.00–21.30 WIB, lokasi sama dengan Taman Balekambang).
   - *Atraksi Prajurit Kasunanan* (hanya ada Sabtu sore pukul 16.00–17.30 WIB).
   - *Solo Menari* (acara tahunan setiap akhir April).
   - *Solo Keroncong Festival* (acara tahunan setiap bulan Juli).
   Dari penyaringan ini tersisa **11 tempat wisata siang resmi** (`id = 1..11`).

2. **Menambahkan 6 destinasi wisata siang utama Kota Solo** (`id = 12..17`) yang belum tercakup sebagai objek kunjungan siang di data awal:
   - *Keraton Kasunanan Surakarta Hadiningrat* (`id = 12`)
   - *Pasar Antik Triwindu* (`id = 13`)
   - *Kampung Batik Laweyan* (`id = 14`)
   - *Kampung Batik Kauman* (`id = 15`)
   - *Benteng Vastenburg* (`id = 16`)
   - *Pasar Gede Hardjonagoro* (`id = 17` — sekaligus mewakili pusat wisata kuliner tradisional Solo tanpa perlu memasukkan warung/restoran komersial satu per satu).

3. **Mempertahankan seluruh 17 tempat sebagai kandidat (`n = 17`):**
   Ke-17 tempat ini tidak dipangkas lagi secara manual. Pemangkasan rute harus dilakukan oleh algoritma berdasarkan batas waktu dan uang. Ukuran 17 tempat juga pas untuk pengujian algoritma: cukup kecil untuk dihitung solusi pastinya oleh *Brute Force*, tetapi cukup banyak variasi untuk menguji kelemahan *Greedy*.

---

## 2. Penetapan Titik Awal dan Akhir (Depot)

- Dipilih **Stasiun Solo Balapan (`id = 0`)** sebagai titik berangkat sekaligus titik kembali.
- **Alasan:** Stasiun ini berada di tengah kota dan merupakan pintu kedatangan utama wisatawan luar kota yang bepergian sendiri (*solo traveler*) menggunakan kereta api tanpa membawa kendaraan pribadi.
- Total simpul lokasi di dalam model menjadi **18 titik** (`1` Stasiun + `17` tempat wisata).

---

## 3. Penentuan Harga Tiket Masuk (`htm_idr`)

- Setiap tempat wisata dilengkapi tarif tiket masuk reguler wisatawan domestik dewasa pada hari kerja (`htm_idr`) beserta bukti tautannya di kolom `sumber_htm` pada [ttdp_nodes.csv](../data/ttdp_nodes.csv).
- Untuk kawasan terbuka yang gratis masuk pintu utama namun memiliki galeri/workshop opsional berbayar (seperti *Lokananta Bloc*, *Heritage Batik Keris*, *Kampung Batik Kauman*, dan *Laweyan*), nilai `htm_idr` ditetapkan **Rp0** sesuai biaya wajib minimal untuk mengunjungi kawasan tersebut.
- Dari 17 tempat wisata, terdapat **10 tempat gratis (`Rp0`)** dan **7 tempat berbayar (`Rp5.000` s.d. `Rp49.500`)**.

---

## 4. Penentuan Durasi Kunjungan Tiap Tempat (`durasi_kunjungan_menit`)

### Alasan Tidak Dipukul Rata 60 Menit
Jika lama singgah semua tempat disamakan 60 menit, waktu keliling kebun binatang seluas 14 hektare (*Solo Safari*) dianggap sama dengan waktu melihat benteng dari luar (*Benteng Vastenburg*). Dalam literatur *Tourist Trip Design Problem* tanpa profil minat khusus per individu, waktu singgah tiap tempat ditetapkan berdasarkan **rata-rata waktu kunjungan wajar wisatawan (*typical/average visit duration*)** pada tempat tersebut (Souffriau dkk., 2008; Brilhante dkk., 2015; Lim dkk., 2018).

### Aturan Pengambilan Angka Durasi
Agar tidak mengarang angka sendiri, durasi diambil dari sumber resmi pengelola dan panduan wisata terverifikasi (dicatat di kolom `durasi_keterangan` dan `sumber_durasi` pada [ttdp_nodes.csv](../data/ttdp_nodes.csv)) dengan dua aturan tetap:
1. **Jika pengelola punya aturan durasi sesi tur resmi**, gunakan angka resmi tersebut:
   - *Pura Mangkunegaran* (`id=1`): **90 menit** (maksimal durasi sesi tur berpemandu resmi).
   - *Museum Private Tumurun* (`id=6`): **60 menit** (kuota tiket reservasi online 1 jam per sesi).
   - *Musium Batik Danarhadi* (`id=5`): **90 menit** (sesi tur berpemandu koleksi batik & kompleks *nDalem Wuryaningratan*).
2. **Jika panduan wisata mencantumkan rentang waktu kunjungan** (misal 1–2 jam atau 3–4 jam), ambil **batas bawah kunjungan murni** (keliling melihat objek tanpa makan lama di kafe atau ikut kursus membatik opsional), serta nilai tengah **45 menit** untuk orientasi singkat 30–60 menit di area luar *Benteng Vastenburg*:
   - **45 menit (1 tempat):** *Benteng Vastenburg* (`id=16`).
   - **60 menit (12 tempat):** *Museum Keris* (`2`), *Radya Pustaka* (`3`), *Lokananta* (`4`), *Tumurun* (`6`), *Monumen Pers* (`7`), *Heritage Batik Keris* (`8`), *Taman Balekambang* (`10`), *Masjid Sheikh Zeyed* (`11`), *Keraton Kasunanan* (`12`), *Pasar Antik Triwindu* (`13`), *Kampung Batik Kauman* (`15`), dan *Pasar Gede* (`17`).
   - **90 menit (3 tempat):** *Pura Mangkunegaran* (`1`), *Musium Batik Danarhadi* (`5`), dan *Kampung Batik Laweyan* (`14` — kawasan cagar budaya 24 ha).
   - **180 menit (1 tempat):** *Solo Safari* (`9` — batas bawah rentang 3–4 jam).

| ID | Nama Tempat | HTM (`htm_idr`) | Durasi ($c_i$) | Tautan Sumber Durasi (`sumber_durasi`) |
|---:|---|---:|---:|---|
| 1 | Pura Mangkunegaran | Rp35.000 | 90 mnt | [mangkunegaran.id](https://mangkunegaran.id/agenda/pura-mangkunegaran) |
| 2 | Museum Keris | Rp10.000 | 60 mnt | [Rasa Madu](https://www.rasamaduheritage.com/en/blog/wisata-sejarah-budaya-di-solo-rute-1-hari-tips-kunjungan) ; [UPT Museum](https://uptmuseum.surakarta.go.id/?p=ms&id=19) |
| 3 | Museum Radya Pustaka | Rp10.000 | 60 mnt | [Rasa Madu](https://www.rasamaduheritage.com/en/blog/wisata-sejarah-budaya-di-solo-rute-1-hari-tips-kunjungan) ; [UPT Museum](https://uptmuseum.surakarta.go.id/?p=ms&id=20) |
| 4 | Museum Lokananta | Rp0 | 60 mnt | [Visit Solo](https://visitsolo.id/en/explore/attraction/lokananta) ; [lokanantabloc.com](https://lokanantabloc.com/) |
| 5 | Musium Batik Danarhadi | Rp40.000 | 90 mnt | [Atourin](https://atourin.com/destination/surakarta/museum-batik-danar-hadi) ; [Pariwisata Solo](https://pariwisatasolo.surakarta.go.id/pesona-batik-nusantara-di-museum-danar-hadi-solo/) |
| 6 | Museum Private Tumurun | Rp0 | 60 mnt | [tumurunmuseum.org](https://www.tumurunmuseum.org/en/ticket) |
| 7 | Monumen Pers Nasional | Rp0 | 60 mnt | [mpn.komdigi.go.id](https://mpn.komdigi.go.id/reservasi/) |
| 8 | Heritage Batik Keris | Rp0 | 60 mnt | [Detik Travel](https://travel.detik.com/domestic-destination/d-7053684/nongkrong-ala-putri-keraton-di-istana-heritage-batik-keris-solo) ; [Trip.com](https://www.trip.com/moments/detail/surakarta-1518-11728110/) |
| 9 | Solo Safari | Rp49.500 | 180 mnt | [Taman Safari](https://tamansafari.com/what-to-expect-at-solo-safari/) ; [Detik Travel](https://travel.detik.com/travel-news/d-7143522/ini-dia-waktu-berkunjung-terbaik-ke-solo-safari) |
| 10 | Taman Balekambang | Rp5.000 | 60 mnt | [Atourin](https://atourin.com/destination/surakarta/taman-balekambang-surakarta) ; [Kompas Travel](https://travel.kompas.com/read/2026/05/12/180600827/harga-tiket-dan-jam-buka-terkini-taman-balekambang-solo-mei-2026) |
| 11 | Masjid Raya Sheikh Zeyed | Rp0 | 60 mnt | [Setda Surakarta](https://setda.surakarta.go.id/page/detail_berita/masjid-raya-sheikh-zayed-solo-menjadi-destinasi-wisata-religi-yang-megah-dan-informatif) ; [Kompas](https://cahaya.kompas.com/aktual/26D03235501590/ingin-berkunjung-ke-masjid-sheikh-zayed-solo-simak-dulu-aturan-dan-jam) |
| 12 | Keraton Kasunanan Surakarta | Rp30.000 | 60 mnt | [Rasa Madu](https://www.rasamaduheritage.com/en/blog/wisata-sejarah-budaya-di-solo-rute-1-hari-tips-kunjungan) ; [Kumparan](https://kumparan.com/kitty-katherina/berkunjung-ke-keraton-surakarta-penyegaran-pelajaran-sejarah-22ecrSNCvKz) |
| 13 | Pasar Antik Triwindu | Rp0 | 60 mnt | [Visit Jateng](https://visitjawatengah.jatengprov.go.id/id/artikel/pasar-triwindu-surga-barang-antik-di-kota-solo) ; [Atourin](https://atourin.com/destination/surakarta/pasar-triwindu-ngarsopuro) |
| 14 | Kampung Batik Laweyan | Rp0 | 90 mnt | [Visit Jateng](https://visitjawatengah.jatengprov.go.id/en/shopping/laweyan-batik-village) ; [kampoengbatiklaweyan.org](https://kampoengbatiklaweyan.org/) |
| 15 | Kampung Batik Kauman | Rp0 | 60 mnt | [Visit Jateng](https://visitjawatengah.jatengprov.go.id/id/belanja/kampung-batik-kauman) ; [Jadesta Kemenpar](https://jadesta.kemenpar.go.id/desa/_batik_kauman) |
| 16 | Benteng Vastenburg | Rp0 | 45 mnt | [Detik Jateng](https://www.detik.com/jateng/wisata/d-7084806/sejarah-benteng-vastenburg-solo-fungsi-jam-buka-dan-daya-tarik) ; [Traveloka](https://www.traveloka.com/id-id/explore/destination/benteng-vastenburg-jejak-kolonial-di-jantung-kota-solo/1010125) |
| 17 | Pasar Gede Hardjonagoro | Rp0 | 60 mnt | [Rasa Madu](https://www.rasamaduheritage.com/en/blog/wisata-sejarah-budaya-di-solo-rute-1-hari-tips-kunjungan) ; [Kompas Food](https://www.kompas.com/food/read/2026/03/02/171700175/rekomendasi-tempat-makan-di-solo-ala-influencer-winona-ada-warung-sate) |

---

## Referensi Tahap 1
1. Dinas Pariwisata Kota Surakarta. Data Kunjungan Obyek Daya Tarik Wisata (ODTW) Kota Surakarta ([dataset.csv](../data/dataset.csv)).
2. Souffriau, W., Vansteenwegen, P., Vertommen, J., Vanden Berghe, G., & Van Oudheusden, D. (2008). A personalized tourist trip design algorithm for mobile tourist guides. *Applied Artificial Intelligence*, 22(10), 964–985. https://doi.org/10.1080/08839510802379626
3. Brilhante, I. R., Macedo, J. A., Nardini, F. M., Perego, R., & Renso, C. (2015). On planning sightseeing tours with TripBuilder. *Information Processing & Management*, 51(2), 1–15. https://doi.org/10.1016/j.ipm.2014.10.003
4. Lim, K. H., Chan, J., Leckie, C., & Karunasekera, S. (2018). Personalized trip recommendation for tourists based on user interests, points of interest visit durations and visit recency. *Knowledge and Information Systems*, 54(2), 375–406. https://doi.org/10.1007/s10115-017-1056-y
5. Sumber resmi tiket & durasi tiap tempat wisata: tercantum lengkap per baris pada kolom `sumber_htm` dan `sumber_durasi` di [ttdp_nodes.csv](../data/ttdp_nodes.csv) (meliputi `mangkunegaran.id`, `tumurunmuseum.org`, `uptmuseum.surakarta.go.id`, `mpn.komdigi.go.id`, `tamansafari.com`, `visitjawatengah.jatengprov.go.id`, `visitsolo.id`, dan `jadesta.kemenpar.go.id`).
