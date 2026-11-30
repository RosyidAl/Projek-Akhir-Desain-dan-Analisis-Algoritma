PANDUAN SOLVER HELD-KARP ADAPTASI MCOP

1. PEMASANGAN
Salin held_karp_mcop.py ke folder scripts/ dalam repositori proyek.
Skrip memakai Python 3.10+ dan pustaka standar, tanpa instalasi paket tambahan.
Tiga CSV tetap berada di folder data/. Skrip tidak mengubah CSV.

2. MENJALANKAN
Buka terminal di folder utama repositori, lalu jalankan satu baris berikut:

python scripts/held_karp_mcop.py --data-dir data --budget 100000 --max-minutes 360 --output results/held_karp_360_100000.json

Angka 100000 dan 360 adalah contoh uji, bukan penetapan skenario final kelompok.
Jangan menulis Rp atau pemisah ribuan pada --budget.
Untuk membatasi kandidat ke enam POI tertentu:

python scripts/held_karp_mcop.py --data-dir data --budget 100000 --max-minutes 360 --poi-ids 1,2,3,4,5,6 --output results/held_karp_subset.json

POI yang dibatasi adalah kandidat; solver tetap memilih sebagian berdasarkan
batas biaya/waktu. Kandidat dan ID-nya harus sama untuk algoritma pembanding.

3. ATURAN YANG DIIMPLEMENTASIKAN
- Depot ID 0; berangkat dan kembali ke depot, minimal satu POI dikunjungi.
- Setiap POI maksimal dikunjungi sekali. Graf berarah tidak disimetriskan.
- Biaya memakai Visit Cost secara langsung: transportasi + tiket tujuan.
  HTM tidak ditambahkan dua kali. Kepulangan ke depot tetap berbiaya.
- Durasi = waktu perjalanan, termasuk pulang, + durasi singgah setiap POI.
- Urutan pemilihan solusi: skor terbesar, biaya terkecil, waktu tersingkat.
  Aturan seri ini diterapkan juga antarhimpunan POI berbeda yang skornya sama.
- Keadaan DP adalah (mask POI terpilih, POI terakhir).
  Satu keadaan mempertahankan beberapa label biaya-waktu yang tidak didominasi.
- Rute disimpan dalam label untuk rekonstruksi. Lapisan DP lama dilepas
  setelah seluruh perluasannya selesai.
- Angka desimal CSV diubah ke bilangan bulat berskala untuk perbandingan tepat.
  Waktu tidak dibulatkan menjadi menit utuh; skor memakai nilai dari CSV.
- Pemangkasan memakai batas bawah kepulangan dari lintasan terpendek,
  bukan menganggap perjalanan pulang langsung selalu paling murah/cepat.
- Bila tidak ada tur nonkosong yang memenuhi batas, status = infeasible.

4. MEMBACA HASIL
status: optimal atau infeasible.
route_ids / route_names: rute lengkap termasuk depot pada kedua ujung.
selected_poi_ids / poi_count: urutan dan jumlah POI terpilih.
total_score: jumlah skor POI terpilih.
total_cost_idr: seluruh pengeluaran transportasi + tiket.
total_duration_min: waktu perjalanan + kunjungan.
total_travel_min / total_visit_min: rincian kedua komponen waktu.
legs: rincian biaya dan waktu setiap perpindahan, termasuk pulang.
runtime_seconds: satu pengukuran waktu solver, termasuk penyiapan DP dan
batas bawah; tidak termasuk membaca CSV, penulisan JSON, atau cetak terminal.
stats: jumlah perluasan, label, dan keadaan untuk mempelajari perilaku DP.
input_sha256: penanda isi berkas agar eksperimen bisa dilacak.
Jumlah label bukan ukuran penggunaan memori dalam MB.

Optimal berarti optimal terhadap nilai CSV, kandidat, dan asumsi model ini.
Skrip tidak memeriksa jam buka, hari operasional, reservasi, kemacetan, makan,
waktu tunggu ojol, atau kebenaran sumber tarif dan durasi.


