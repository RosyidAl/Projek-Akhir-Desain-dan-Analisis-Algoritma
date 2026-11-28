# Tahap 4: Perumusan Biaya Ojol dan Total Biaya Kunjungan (*Visit Cost*)

File hasil tahap ini: [ttdp_accom_cost_matrix_idr.csv](../data/ttdp_accom_cost_matrix_idr.csv), [ttdp_visit_cost_matrix_idr.csv](../data/ttdp_visit_cost_matrix_idr.csv), dan kolom biaya pada [ttdp_edges.csv](../data/ttdp_edges.csv).

---

## 1. Masalah Awal: Kenapa Batas Uang Tidak Boleh Hanya Menghitung Tiket Masuk?

Dari 17 tempat wisata di [ttdp_nodes.csv](../data/ttdp_nodes.csv), **10 tempat memiliki harga tiket masuk Rp0 (gratis)**.

Jika batasan anggaran ($B_{\max}$) hanya menghitung harga tiket masuk:
- Wisatawan dapat mengunjungi 6–7 tempat gratis ber-skor tinggi (seperti *Pasar Gede*, *Masjid Sheikh Zeyed*, *Benteng Vastenburg*, *Lokananta*, *Tumurun*, *Monumen Pers*, dan *Kauman*) dengan total pengeluaran tercatat **Rp0**.
- Akibatnya, batasan anggaran menjadi tidak berguna karena tidak pernah membatasi rute.

### Solusi: Konsep *Visit Cost* (Ongkos Jalan + Tiket Masuk)
Biaya setiap perpindahan dari titik $i$ menuju tempat wisata $j$ digabung menjadi **Total Biaya Kunjungan (*Visit Cost*)**:
$$\text{VisitCost}_{ij} = C(d_{ij}) + H_j$$
dengan $C(d_{ij})$ adalah ongkos ojol dari $i$ ke $j$ berdasarkan jarak jalan raya $d_{ij}$, dan $H_j$ adalah harga tiket masuk tempat $j$ (untuk kepulangan ke Stasiun Solo Balapan, $H_0 = 0$).

Dengan cara ini:
1. Tidak ada lagi langkah perpindahan yang biayanya Rp0.
2. Tempat wisata gratis yang letaknya jauh (di atas 4 km, seperti *Lokananta* atau *Laweyan*) tetap membutuhkan ongkos ojol lebih mahal dibandingkan tempat yang dekat.

---

## 2. Dasar Regulasi Resmi Tarif Ojol Motor

Agar rumus ongkos ojol $C(d_{ij})$ tidak dikarang sendiri, perhitungannya diturunkan langsung dari tiga dokumen hukum resmi di folder `references/` dengan mengambil **batas atas (*upper bound*)**:

1. **Kepmenhub RI Nomor KP 667 Tahun 2022** (*beserta perubahannya di KP 1001 Tahun 2022*):
   - **Zonasi (Diktum KELIMA):** Jawa selain Jabodetabek (termasuk Kota Solo) masuk ke dalam **Zona I**.
   - **Tarif Minimal 4 km Pertama (Diktum KEEMPAT & Lampiran II Zona I):** rentang Rp8.000–Rp10.000; diambil batas atas **Rp10.000** untuk jarak $0 < d_{ij} \le 4\text{ km}$.
   - **Tarif per Kilometer Selanjutnya (Lampiran II Zona I):** rentang Rp2.000–Rp2.500/km; diambil batas atas **Rp2.500/km** untuk sisa jarak di atas $4\text{ km}$.
   - **Diktum KETIGA:** angka di atas adalah pendapatan bersih pengemudi ($C_{\text{pengemudi}}$), belum termasuk biaya layanan aplikasi yang dibayar penumpang:
     $$C_{\text{pengemudi}}(d_{ij}) = \begin{cases} 0, & \text{jika } d_{ij} \le 0 \\ 10.000, & \text{jika } 0 < d_{ij} \le 4\text{ km} \\ 10.000 + 2.500 \times (d_{ij} - 4), & \text{jika } d_{ij} > 4\text{ km} \end{cases}$$

2. **Perpres RI Nomor 27 Tahun 2026** (*tentang Pelindungan Ekosistem Transportasi Berbasis Platform Digital*):
   - **Pasal 1 angka 7–9:** total tagihan yang dibayar penumpang (*Biaya Jasa Layanan Transportasi*, $C$) adalah penjumlahan biaya pengemudi ($C_{\text{pengemudi}}$) dan biaya aplikasi ($C_{\text{aplikasi}}$).
   - **Pasal 12:** biaya layanan aplikasi dikenakan **paling banyak 8%** dari total tagihan layanan ($C_{\text{aplikasi}} = 0,08 \times C$).
   - Maka pada batas atas 8% berlaku:
     $$C = C_{\text{pengemudi}} + 0,08 C \implies 0,92 C = C_{\text{pengemudi}} \implies C = \frac{C_{\text{pengemudi}}}{0,92}$$

---

## 3. Rumus Akhir Ongkos Ojol $C(d_{ij})$

Mengikuti pembulatan transaksi ke kelipatan **Rp500 terdekat**, rumus ongkos ojol yang dibayar wisatawan untuk setiap perpindahan $i \to j$ adalah:

$$C(d_{ij}) = \text{round}_{500}\!\left(\begin{cases} 0, & \text{jika } d_{ij} \le 0 \\ \dfrac{10.000}{0,92} = \mathbf{\text{Rp}11.000}, & \text{jika } 0 < d_{ij} \le 4\text{ km} \\[8pt] \dfrac{10.000 + 2.500 \times (d_{ij} - 4)}{0,92}, & \text{jika } d_{ij} > 4\text{ km} \end{cases}\right)$$

### Gambaran Angka Hasil Perhitungan pada 306 Jalur di Solo
- **Ongkos Ojol Termurah ($\le 4\text{ km}$):** **Rp11.000** (misal *Stasiun Balapan $\to$ Pura Mangkunegaran* `1,91 km`).
- **Ongkos Ojol Jarak Menengah:** **Rp13.000** (misal *Stasiun Balapan $\to$ Solo Safari* `4,76 km`).
- **Ongkos Ojol Terjauh:** **Rp25.000** (*Solo Safari $\to$ Kampung Batik Laweyan* `9,19 km`).
- **Total *Visit Cost* ($\text{Ongkos Ojol} + \text{HTM}$):** berkisar antara **Rp11.000** hingga **Rp73.500**.

Karena jarak jalan raya ($d_{ij}$) sudah bekerja langsung menentukan mahalnya ongkos ojol $C(d_{ij})$, maka kita tidak perlu lagi memasang batasan kilometer maksimal ($D_{\max}$) yang terpisah—cukup dibatasi lewat **Waktu ($T_{\max}$)** dan **Uang ($B_{\max}$)**.

---

## Referensi Tahap 4
1. Kementerian Perhubungan Republik Indonesia. (2022). *Keputusan Menteri Perhubungan Nomor KP 667 Tahun 2022 tentang Pedoman Perhitungan Biaya Jasa Penggunaan Sepeda Motor yang Digunakan untuk Kepentingan Masyarakat yang Dilakukan dengan Aplikasi* ([5440bb4d9fd0e3c3d3aaa51f59f84752.2022kpkemenhub667.pdf](../references/5440bb4d9fd0e3c3d3aaa51f59f84752.2022kpkemenhub667.pdf)).
2. Kementerian Perhubungan Republik Indonesia. (2022). *Keputusan Menteri Perhubungan Nomor KP 1001 Tahun 2022 tentang Perubahan atas Keputusan Menteri Perhubungan Nomor KP 667 Tahun 2022* ([KEPMENHUB-KP-1001-2022.pdf](../references/KEPMENHUB-KP-1001-2022.pdf)).
3. Presiden Republik Indonesia. (2026). *Peraturan Presiden Nomor 27 Tahun 2026 tentang Pelindungan Ekosistem Transportasi Berbasis Platform Digital* ([PERPRES-27-2026.pdf](../references/PERPRES-27-2026.pdf)).
