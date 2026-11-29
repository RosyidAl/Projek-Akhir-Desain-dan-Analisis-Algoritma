"""Compute AHP-SAW POI scores and Visit Cost matrices for the Solo TTDP dataset.

Implements:
- Analytic Hierarchy Process (AHP, Saaty 1980) for objective-consistent weights
  over 2 benefit criteria: Rating > Popularitas (log reviews)
- Simple Additive Weighting (SAW) with scale-anchored / ratio normalization
- Piecewise linear motorcycle ride-hailing (Ojol) accommodation cost C(d) rounded to nearest Rp500
  (aligned with Kepmenhub Nomor KP 667 Tahun 2022 jo. KP 1001 Tahun 2022 Zona I Upper Bound
  and Perpres Nomor 27 Tahun 2026 Pasal 12 maximum 8% platform service fee)
- Visit Cost matrix: VisitCost(i -> j) = C(d_ij) + HTM_j
- Updates `data/ttdp_nodes.csv`, `data/ttdp_edges.csv`,
  `data/ttdp_accom_cost_matrix_idr.csv`, `data/ttdp_visit_cost_matrix_idr.csv`,
  and `data/ahp_saw_detail.csv`
"""

import csv
import math
import os
from typing import Any

import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NODES_CSV = os.path.join(BASE_DIR, "data", "ttdp_nodes.csv")
DIST_CSV = os.path.join(BASE_DIR, "data", "ttdp_distance_matrix_km.csv")
EDGES_CSV = os.path.join(BASE_DIR, "data", "ttdp_edges.csv")
ACCOM_CSV = os.path.join(BASE_DIR, "data", "ttdp_accom_cost_matrix_idr.csv")
VISIT_COST_CSV = os.path.join(BASE_DIR, "data", "ttdp_visit_cost_matrix_idr.csv")
LEGACY_DYN_SCORE_CSV = os.path.join(BASE_DIR, "data", "ttdp_dynamic_score_matrix.csv")
DETAIL_CSV = os.path.join(BASE_DIR, "data", "ahp_saw_detail.csv")

# Saaty Random Index for n=1..5
RI_TABLE = {1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12}

# Empirical POI-specific visit/service duration c_i (in minutes) with full source transparency.
# Extraction rule:
# 1. Official session duration if enforced by venue management (Mangkunegaran 90m, Tumurun 60m, Danar Hadi guided tour 90m).
# 2. Lower bound of stated sightseeing range (excluding optional dining/workshops) for 1-2h / 1.5-2h / 3-4h venues,
#    and midpoint (45m) for short 30-60m outdoor colonial fort orientation (Benteng Vastenburg).
POI_DURATION_REFS: dict[int, dict[str, Any]] = {
    0: {
        "durasi": 0,
        "keterangan": "Titik awal dan akhir perjalanan (Depot); tidak ada durasi singgah wisata (0 menit)",
        "sumber": "Titik Depot (Start/End)",
    },
    1: {
        "durasi": 90,
        "keterangan": "Maksimal 90 menit (1,5 jam) sesuai aturan durasi sesi tur berpemandu resmi Pura Mangkunegaran",
        "sumber": "https://mangkunegaran.id/agenda/pura-mangkunegaran",
    },
    2: {
        "durasi": 60,
        "keterangan": "Estimasi kunjungan 60-90 menit menjelajahi koleksi keris 4 lantai dan diorama (diambil batas bawah 60 menit)",
        "sumber": "https://www.rasamaduheritage.com/en/blog/wisata-sejarah-budaya-di-solo-rute-1-hari-tips-kunjungan | https://uptmuseum.surakarta.go.id/?p=ms&id=19",
    },
    3: {
        "durasi": 60,
        "keterangan": "Estimasi kunjungan 60 menit menjelajahi ruang pamer naskah kuno, arca, dan wayang",
        "sumber": "https://www.rasamaduheritage.com/en/blog/wisata-sejarah-budaya-di-solo-rute-1-hari-tips-kunjungan | https://uptmuseum.surakarta.go.id/?p=ms&id=20",
    },
    4: {
        "durasi": 60,
        "keterangan": "Eksplorasi mandiri area publik Lokananta Bloc 60 menit (sesi penuh galeri musik + area kreatif 60-120 menit)",
        "sumber": "https://visitsolo.id/en/explore/attraction/lokananta | https://lokanantabloc.com/",
    },
    5: {
        "durasi": 90,
        "keterangan": "Sesi tur berpemandu koleksi batik kuno dan kompleks nDalem Wuryaningratan 60-90 menit (diambil sesi penuh 90 menit)",
        "sumber": "https://atourin.com/destination/surakarta/museum-batik-danar-hadi | https://pariwisatasolo.surakarta.go.id/pesona-batik-nusantara-di-museum-danar-hadi-solo/",
    },
    6: {
        "durasi": 60,
        "keterangan": "Durasi sesi kunjungan ruang pamer resmi tepat 60 menit (1 jam) per kuota tiket reservasi online",
        "sumber": "https://www.tumurunmuseum.org/en/ticket | https://www.tumurunmuseum.org/en/plan-your-visit",
    },
    7: {
        "durasi": 60,
        "keterangan": "Eksplorasi individu 60 menit (aturan reservasi resmi Komdigi menetapkan kunjungan terpadu rombongan maks. 90 menit)",
        "sumber": "https://mpn.komdigi.go.id/reservasi/ | https://mpn.komdigi.go.id/",
    },
    8: {
        "durasi": 60,
        "keterangan": "Estimasi kunjungan 60-120 menit melihat arsitektur cagar budaya Omah Lowo dan galeri batik tanpa bersantap di kafe (diambil 60 menit)",
        "sumber": "https://travel.detik.com/domestic-destination/d-7053684/nongkrong-ala-putri-keraton-di-istana-heritage-batik-keris-solo | https://www.trip.com/moments/detail/surakarta-1518-11728110/",
    },
    9: {
        "durasi": 180,
        "keterangan": "Estimasi kunjungan 3-4 jam (180-240 menit) menjelajahi kawasan taman satwa seluas 14 hektare (diambil batas bawah 180 menit)",
        "sumber": "https://tamansafari.com/what-to-expect-at-solo-safari/ | https://travel.detik.com/travel-news/d-7143522/ini-dia-waktu-berkunjung-terbaik-ke-solo-safari",
    },
    10: {
        "durasi": 60,
        "keterangan": "Estimasi kunjungan 60-120 menit berjalan santai di taman botani, skywalk, dan area taman rusa (diambil batas bawah 60 menit)",
        "sumber": "https://atourin.com/destination/surakarta/taman-balekambang-surakarta | https://travel.kompas.com/read/2026/05/12/180600827/harga-tiket-dan-jam-buka-terkini-taman-balekambang-solo-mei-2026",
    },
    11: {
        "durasi": 60,
        "keterangan": "Estimasi kunjungan 60-90 menit mengagumi arsitektur masjid, pelataran, dan wisata religi (diambil batas bawah 60 menit)",
        "sumber": "https://setda.surakarta.go.id/page/detail_berita/masjid-raya-sheikh-zayed-solo-menjadi-destinasi-wisata-religi-yang-megah-dan-informatif | https://cahaya.kompas.com/aktual/26D03235501590/ingin-berkunjung-ke-masjid-sheikh-zayed-solo-simak-dulu-aturan-dan-jam",
    },
    12: {
        "durasi": 60,
        "keterangan": "Estimasi kunjungan 30-90 menit menyusuri pelataran dan ruang koleksi Museum Keraton Surakarta (diambil 60 menit)",
        "sumber": "https://www.rasamaduheritage.com/en/blog/wisata-sejarah-budaya-di-solo-rute-1-hari-tips-kunjungan | https://kumparan.com/kitty-katherina/berkunjung-ke-keraton-surakarta-penyegaran-pelajaran-sejarah-22ecrSNCvKz",
    },
    13: {
        "durasi": 60,
        "keterangan": "Estimasi kunjungan 60-90 menit menyusuri lorong pasar wisata barang antik 2 lantai di kawasan Ngarsopuro (diambil batas bawah 60 menit)",
        "sumber": "https://visitjawatengah.jatengprov.go.id/id/artikel/pasar-triwindu-surga-barang-antik-di-kota-solo | https://atourin.com/destination/surakarta/pasar-triwindu-ngarsopuro",
    },
    14: {
        "durasi": 90,
        "keterangan": "Estimasi walking tour 90-120 menit menjelajahi kawasan cagar budaya rumah saudagar batik seluas 24 hektare tanpa workshop (diambil batas bawah 90 menit)",
        "sumber": "https://visitjawatengah.jatengprov.go.id/en/shopping/laweyan-batik-village | https://kampoengbatiklaweyan.org/",
    },
    15: {
        "durasi": 60,
        "keterangan": "Estimasi kunjungan 60-120 menit menyusuri gang historis arsitektur Indisch dan galeri batik tanpa workshop (diambil batas bawah 60 menit)",
        "sumber": "https://visitjawatengah.jatengprov.go.id/id/belanja/kampung-batik-kauman | https://jadesta.kemenpar.go.id/desa/_batik_kauman",
    },
    16: {
        "durasi": 45,
        "keterangan": "Estimasi kunjungan singkat 30-60 menit orientasi dan dokumentasi cagar budaya benteng kolonial di area luar (diambil nilai tengah 45 menit)",
        "sumber": "https://www.detik.com/jateng/wisata/d-7084806/sejarah-benteng-vastenburg-solo-fungsi-jam-buka-dan-daya-tarik | https://www.traveloka.com/id-id/explore/destination/benteng-vastenburg-jejak-kolonial-di-jantung-kota-solo/1010125",
    },
    17: {
        "durasi": 60,
        "keterangan": "Estimasi kunjungan 60-120 menit menikmati arsitektur heritage pasar dan mencicipi jajanan kuliner tradisional (diambil batas bawah 60 menit)",
        "sumber": "https://www.rasamaduheritage.com/en/blog/wisata-sejarah-budaya-di-solo-rute-1-hari-tips-kunjungan | https://www.kompas.com/food/read/2026/03/02/171700175/rekomendasi-tempat-makan-di-solo-ala-influencer-winona-ada-warung-sate",
    },
}


def round_nearest_500(val: float) -> int:
    """Round a Rupiah value to the nearest Rp500 multiple."""
    return int(500 * math.floor((val + 250.0) / 500.0))


def compute_accom_cost_idr(distance_km: float) -> int:
    """Compute piecewise linear motorcycle ride-hailing (Ojol) cost C(d) in IDR.

    Regulatory basis (Upper Bound / Batas Atas):
    1. Kepmenhub No. KP 667 Tahun 2022 (jo. KP 1001 Tahun 2022), Diktum KEEMPAT & Lampiran II Zona I
       (Jawa selain Jabodetabek, termasuk Surakarta):
       - Biaya jasa minimal (0 < d <= 4 km), batas atas: Rp10,000
       - Biaya jasa per km lanjutan (d > 4 km), batas atas: Rp2,500/km
    2. Perpres No. 27 Tahun 2026 Pasal 1 angka 7-9 & Pasal 12:
       - Biaya Layanan Aplikasi Platform Digital paling banyak 8% dari Biaya Jasa Layanan Transportasi:
         C_konsumen = C_pengemudi / (1 - 0.08) = C_pengemudi / 0.92, dibulatkan ke Rp500 terdekat.
       - For 0 < d <= 4 km: round_500(10,000 / 0.92) = Rp11,000
       - For d > 4 km     : round_500((10,000 + 2,500 * (d - 4)) / 0.92)
    """
    if distance_km <= 0.0:
        return 0
    if distance_km <= 4.0:
        driver_fare = 10000.0
    else:
        driver_fare = 10000.0 + 2500.0 * (distance_km - 4.0)
    total_consumer_fare = driver_fare / 0.92
    return round_nearest_500(total_consumer_fare)


def compute_ahp_weights() -> dict[str, Any]:
    """Compute AHP weights for 2 benefit criteria: [Rating, Popularitas].

    HTM and travel cost are excluded from skor_poi because they are explicitly
    accounted for inside VisitCost(i -> j) = C(d_ij) + HTM_j in the budget
    constraint B_max and Level-3 routing efficiency tie-breaker.
    Pairwise comparison matrix A (2x2): Rating vs Popularitas = 2.
    """
    A = np.array(
        [
            [1.0, 2.0],
            [0.5, 1.0],
        ],
        dtype=float,
    )
    n = A.shape[0]
    col_sums = A.sum(axis=0)
    A_norm = A / col_sums
    w = A_norm.mean(axis=1)

    Aw = A @ w
    lambda_max = float(np.mean(Aw / w))
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = RI_TABLE[n]
    cr = ci / ri if ri > 0 else 0.0

    return {
        "matrix": A,
        "weights": w,
        "lambda_max": lambda_max,
        "ci": ci,
        "ri": ri,
        "cr": cr,
    }


def run() -> None:
    ahp = compute_ahp_weights()
    w1, w2 = ahp["weights"]

    with open(NODES_CSV, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        orig_fields = list(reader.fieldnames or [])
        nodes = list(reader)

    pois = [n for n in nodes if int(n["id"]) > 0]
    u_max = max(int(p["jumlah_ulasan_gmaps"]) for p in pois)
    ln_u_max = math.log1p(u_max)

    detail_rows: list[dict[str, Any]] = []
    score_by_id: dict[str, str] = {"0": "0.00"}

    for p in pois:
        r_val = float(p["rating_gmaps"])
        u_val = int(p["jumlah_ulasan_gmaps"])
        h_val = int(p["htm_idr"])

        ln_u = math.log1p(u_val)
        n_r = r_val / 5.0
        n_p = ln_u / ln_u_max

        c_r = w1 * n_r * 100.0
        c_p = w2 * n_p * 100.0
        skor = round(c_r + c_p, 2)

        score_by_id[p["id"]] = f"{skor:.2f}"
        pid = int(p["id"])
        detail_rows.append(
            {
                "id": pid,
                "nama_tempat": p["nama_tempat"],
                "durasi_kunjungan_menit": POI_DURATION_REFS[pid]["durasi"],
                "rating_gmaps": r_val,
                "jumlah_ulasan_gmaps": u_val,
                "ln_ulasan": round(ln_u, 4),
                "htm_idr": h_val,
                "norm_rating": round(n_r, 4),
                "norm_popularitas": round(n_p, 4),
                "kontribusi_rating": round(c_r, 2),
                "kontribusi_popularitas": round(c_p, 2),
                "skor_poi": skor,
            }
        )

    # Sort detail rows descending by skor_poi and assign rank
    detail_rows.sort(key=lambda x: (-x["skor_poi"], x["id"]))
    for rank, row in enumerate(detail_rows, 1):
        row["rank"] = rank

    # Update ttdp_nodes.csv idempotently with durasi_kunjungan_menit, durasi_keterangan, skor_poi, and sumber_durasi
    new_fields = [
        c
        for c in orig_fields
        if c not in ("skor_poi", "durasi_kunjungan_menit", "durasi_keterangan", "sumber_durasi")
    ]
    dur_idx = new_fields.index("hari_operasional") + 1
    new_fields.insert(dur_idx, "durasi_kunjungan_menit")
    new_fields.insert(dur_idx + 1, "durasi_keterangan")
    insert_idx = new_fields.index("jumlah_ulasan_gmaps") + 1
    new_fields.insert(insert_idx, "skor_poi")
    sumber_idx = new_fields.index("sumber_htm") + 1
    new_fields.insert(sumber_idx, "sumber_durasi")

    for n in nodes:
        nid = int(n["id"])
        n["durasi_kunjungan_menit"] = str(POI_DURATION_REFS[nid]["durasi"])
        n["durasi_keterangan"] = POI_DURATION_REFS[nid]["keterangan"]
        n["sumber_durasi"] = POI_DURATION_REFS[nid]["sumber"]
        n["skor_poi"] = score_by_id[n["id"]]

    with open(NODES_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=new_fields)
        writer.writeheader()
        writer.writerows(nodes)

    detail_cols = [
        "rank",
        "id",
        "nama_tempat",
        "durasi_kunjungan_menit",
        "rating_gmaps",
        "jumlah_ulasan_gmaps",
        "ln_ulasan",
        "htm_idr",
        "norm_rating",
        "norm_popularitas",
        "kontribusi_rating",
        "kontribusi_popularitas",
        "skor_poi",
    ]
    with open(DETAIL_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=detail_cols)
        writer.writeheader()
        writer.writerows(detail_rows)

    # Compute accommodation cost C(d_ij) and visit cost C(d_ij) + HTM_j matrices & edges
    htm_by_id = {int(n["id"]): int(n["htm_idr"]) for n in nodes}
    with open(DIST_CSV, "r", encoding="utf-8", newline="") as f:
        dist_rows = list(csv.reader(f))

    id_headers = dist_rows[0]
    accom_matrix: list[list[int]] = []
    visit_matrix: list[list[int]] = []
    accom_lookup: dict[tuple[int, int], int] = {}
    visit_lookup: dict[tuple[int, int], int] = {}

    for i in range(len(nodes)):
        a_row: list[int] = []
        v_row: list[int] = []
        for j in range(len(nodes)):
            d_ij = float(dist_rows[i + 1][j + 1])
            if i == j:
                c_ij = 0
                v_ij = 0
            else:
                c_ij = compute_accom_cost_idr(d_ij)
                v_ij = c_ij + htm_by_id[j]
            a_row.append(c_ij)
            v_row.append(v_ij)
            accom_lookup[(i, j)] = c_ij
            visit_lookup[(i, j)] = v_ij
        accom_matrix.append(a_row)
        visit_matrix.append(v_row)

    with open(ACCOM_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(id_headers)
        for i, n in enumerate(nodes):
            w.writerow([n["id"]] + accom_matrix[i])

    with open(VISIT_COST_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(id_headers)
        for i, n in enumerate(nodes):
            w.writerow([n["id"]] + visit_matrix[i])

    # Remove obsolete dynamic score matrix artifact if present
    if os.path.exists(LEGACY_DYN_SCORE_CSV):
        os.remove(LEGACY_DYN_SCORE_CSV)

    # Enrich data/ttdp_edges.csv with biaya_akomodasi_idr, htm_tujuan_idr, visit_cost_idr (without skor_poi_dinamis)
    with open(EDGES_CSV, "r", encoding="utf-8", newline="") as f:
        edge_rows = list(csv.DictReader(f))

    edge_fields = [
        "from_id",
        "from_name",
        "to_id",
        "to_name",
        "distance_km",
        "duration_min",
        "haversine_km",
        "biaya_akomodasi_idr",
        "htm_tujuan_idr",
        "visit_cost_idr",
    ]
    for er in edge_rows:
        u = int(er["from_id"])
        v = int(er["to_id"])
        er.pop("skor_poi_dinamis", None)
        er["biaya_akomodasi_idr"] = accom_lookup[(u, v)]
        er["htm_tujuan_idr"] = htm_by_id[v]
        er["visit_cost_idr"] = visit_lookup[(u, v)]

    with open(EDGES_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=edge_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(edge_rows)

    print(
        f"AHP weights (2 criteria): w1={w1:.4f}, w2={w2:.4f} | "
        f"lambda_max={ahp['lambda_max']:.4f}, CR={ahp['cr']:.4f} (< 0.10 OK)"
    )
    print(f"Updated {NODES_CSV} with 'skor_poi'")
    print(f"Updated {EDGES_CSV} with 10 clean columns (removed 'skor_poi_dinamis')")
    print(f"Saved {ACCOM_CSV}, {VISIT_COST_CSV}, and {DETAIL_CSV}")


if __name__ == "__main__":
    run()
