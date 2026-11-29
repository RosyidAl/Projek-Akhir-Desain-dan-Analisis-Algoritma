"""Verify completeness, integrity, cost/score formulas, and OSRM matrix validity for the TTDP dataset."""

import csv
import math
import os
import re
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATASET_CSV = os.path.join(BASE_DIR, "data", "dataset.csv")
WISATA_CSV = os.path.join(BASE_DIR, "data", "wisata_solo.csv")
NODES_CSV = os.path.join(BASE_DIR, "data", "ttdp_nodes.csv")
DIST_CSV = os.path.join(BASE_DIR, "data", "ttdp_distance_matrix_km.csv")
DUR_CSV = os.path.join(BASE_DIR, "data", "ttdp_duration_matrix_min.csv")
EDGES_CSV = os.path.join(BASE_DIR, "data", "ttdp_edges.csv")
ACCOM_CSV = os.path.join(BASE_DIR, "data", "ttdp_accom_cost_matrix_idr.csv")
VISIT_COST_CSV = os.path.join(BASE_DIR, "data", "ttdp_visit_cost_matrix_idr.csv")
LEGACY_DYN_SCORE_CSV = os.path.join(BASE_DIR, "data", "ttdp_dynamic_score_matrix.csv")
DETAIL_CSV = os.path.join(BASE_DIR, "data", "ahp_saw_detail.csv")
STEP_DOCS = [
    os.path.join(BASE_DIR, "docs", "tahap_1_kurasi_dataset_poi.md"),
    os.path.join(BASE_DIR, "docs", "tahap_2_graf_jarak_dan_waktu.md"),
    os.path.join(BASE_DIR, "docs", "tahap_3_skor_poi_ahp_saw.md"),
    os.path.join(BASE_DIR, "docs", "tahap_4_biaya_kunjungan_ojol.md"),
    os.path.join(BASE_DIR, "docs", "tahap_5_perumusan_masalah_ttdp.md"),
]
LEGACY_DOCS = [
    os.path.join(BASE_DIR, "docs", "metodologi_skor_poi.md"),
    os.path.join(BASE_DIR, "docs", "alur_berpikir_perancangan.md"),
]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def expected_accom_cost_idr(distance_km: float) -> int:
    if distance_km <= 0.0:
        return 0
    if distance_km <= 4.0:
        driver_fare = 10000.0
    else:
        driver_fare = 10000.0 + 2500.0 * (distance_km - 4.0)
    raw = driver_fare / 0.92
    return int(500 * math.floor((raw + 250.0) / 500.0))


def verify() -> int:
    errors: list[str] = []

    if os.path.exists(LEGACY_DYN_SCORE_CSV):
        errors.append("Obsolete data/ttdp_dynamic_score_matrix.csv still exists (should be deleted)")

    with open(DATASET_CSV, "r", encoding="utf-8", newline="") as f:
        if len(list(csv.DictReader(f))) != 34:
            errors.append("data/dataset.csv row count changed (expected 34)")
    with open(WISATA_CSV, "r", encoding="utf-8", newline="") as f:
        if len(list(csv.DictReader(f))) != 17:
            errors.append("data/wisata_solo.csv row count changed (expected 17)")

    with open(NODES_CSV, "r", encoding="utf-8", newline="") as f:
        nodes = list(csv.DictReader(f))

    if len(nodes) != 18:
        errors.append(f"Expected 18 rows in ttdp_nodes.csv, got {len(nodes)}")

    htm_by_id: dict[int, int] = {}
    for idx, n in enumerate(nodes):
        if int(n["id"]) != idx:
            errors.append(f"Node ID mismatch at row {idx}: got {n['id']}")
        if idx == 0 and n["nama_tempat"] != "Stasiun Solo Balapan":
            errors.append("Node 0 must be Stasiun Solo Balapan")

        htm_by_id[idx] = int(n["htm_idr"])
        if idx == 0 and htm_by_id[idx] != 0:
            errors.append(f"Depot htm_idr must be 0, got {htm_by_id[idx]}")

        for col in [
            "nama_tempat",
            "nama_gmaps",
            "kategori",
            "alamat",
            "url_gmaps",
            "sumber_htm",
            "sumber_durasi",
            "durasi_keterangan",
            "hari_operasional",
        ]:
            if not str(n.get(col, "")).strip():
                errors.append(f"[{n['nama_tempat']}] Empty {col}")
        if n["nama_gmaps"].strip().lower() == "hasil":
            errors.append(f"[{n['nama_tempat']}] nama_gmaps captured 'Hasil' sidebar header")

        try:
            lat, lon = float(n["latitude"]), float(n["longitude"])
            if not (-7.62 <= lat <= -7.52 and 110.75 <= lon <= 110.90):
                errors.append(f"[{n['nama_tempat']}] Out of Surakarta bounds: ({lat}, {lon})")
        except ValueError:
            errors.append(f"[{n['nama_tempat']}] Invalid coordinates")

        for tcol in ("jam_buka", "jam_tutup"):
            if not re.fullmatch(r"\d{2}:\d{2}", n[tcol]):
                errors.append(f"[{n['nama_tempat']}] Invalid {tcol}: {n[tcol]!r}")

        if "durasi_kunjungan_menit" not in n:
            errors.append(f"[{n['nama_tempat']}] Missing durasi_kunjungan_menit")
        else:
            try:
                dur_visit = int(n["durasi_kunjungan_menit"])
                if idx == 0 and dur_visit != 0:
                    errors.append(f"Depot durasi_kunjungan_menit must be 0, got {dur_visit}")
                elif idx > 0:
                    if dur_visit not in (45, 60, 90, 180):
                        errors.append(
                            f"[{n['nama_tempat']}] Unexpected durasi_kunjungan_menit: {dur_visit}"
                        )
                    if "https://" not in str(n.get("sumber_durasi", "")):
                        errors.append(f"[{n['nama_tempat']}] sumber_durasi must contain direct https:// URL")
            except ValueError:
                errors.append(f"[{n['nama_tempat']}] Invalid durasi_kunjungan_menit: {n['durasi_kunjungan_menit']!r}")

        if idx > 0:
            try:
                rate = float(n["rating_gmaps"])
                rev = int(n["jumlah_ulasan_gmaps"])
                if not (1.0 <= rate <= 5.0) or rev <= 0:
                    errors.append(f"[{n['nama_tempat']}] Invalid rating/reviews: {rate}/{rev}")
            except ValueError:
                errors.append(f"[{n['nama_tempat']}] Missing rating/reviews")

    # Pairwise minimum Haversine check (> 0.05 km)
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            d = haversine_km(
                float(nodes[i]["latitude"]), float(nodes[i]["longitude"]),
                float(nodes[j]["latitude"]), float(nodes[j]["longitude"]),
            )
            if d <= 0.05:
                errors.append(
                    f"Duplicate/too-close coordinates ({d:.3f} km): "
                    f"{nodes[i]['nama_tempat']} & {nodes[j]['nama_tempat']}"
                )

    # Full 18x18 Matrix checks (distance, duration, accom_cost, visit_cost)
    with open(DIST_CSV, "r", encoding="utf-8", newline="") as f:
        dist_rows = list(csv.reader(f))
    with open(DUR_CSV, "r", encoding="utf-8", newline="") as f:
        dur_rows = list(csv.reader(f))
    with open(ACCOM_CSV, "r", encoding="utf-8", newline="") as f:
        accom_rows = list(csv.reader(f))
    with open(VISIT_COST_CSV, "r", encoding="utf-8", newline="") as f:
        vcost_rows = list(csv.reader(f))

    expected_header = ["id"] + [str(i) for i in range(18)]
    for m_rows, m_name in (
        (dist_rows, "distance"),
        (dur_rows, "duration"),
        (accom_rows, "accom_cost"),
        (vcost_rows, "visit_cost"),
    ):
        if len(m_rows) != 19:
            errors.append(f"Expected 19 CSV rows in {m_name} matrix, got {len(m_rows)}")
        elif m_rows[0] != expected_header:
            errors.append(f"Header mismatch in {m_name} matrix: {m_rows[0]}")
        else:
            for r_idx in range(1, 19):
                if len(m_rows[r_idx]) != 19 or m_rows[r_idx][0] != str(r_idx - 1):
                    errors.append(f"Row {r_idx} structure/ID mismatch in {m_name} matrix")

    for i in range(18):
        for j in range(18):
            d_val = float(dist_rows[i + 1][j + 1])
            t_val = float(dur_rows[i + 1][j + 1])
            ac_val = int(accom_rows[i + 1][j + 1])
            vc_val = int(vcost_rows[i + 1][j + 1])
            if i == j:
                if d_val != 0.0 or t_val != 0.0 or ac_val != 0 or vc_val != 0:
                    errors.append(
                        f"Non-zero diagonal at ({i},{j}): d={d_val}, t={t_val}, ac={ac_val}, vc={vc_val}"
                    )
            else:
                if not (0.05 < d_val < 25.0) or not (0.1 < t_val < 60.0):
                    errors.append(f"Suspicious matrix value at ({i}->{j}): d={d_val}km, t={t_val}min")
                hav = haversine_km(
                    float(nodes[i]["latitude"]), float(nodes[i]["longitude"]),
                    float(nodes[j]["latitude"]), float(nodes[j]["longitude"]),
                )
                if d_val < 0.95 * hav:
                    errors.append(f"Road distance < 0.95*haversine at ({i}->{j}): road={d_val}, hav={hav:.3f}")
                exp_ac = expected_accom_cost_idr(d_val)
                exp_vc = exp_ac + htm_by_id[j]
                if ac_val != exp_ac:
                    errors.append(f"accom_cost matrix mismatch at ({i}->{j}): got {ac_val}, expected {exp_ac}")
                if vc_val != exp_vc:
                    errors.append(f"visit_cost matrix mismatch at ({i}->{j}): got {vc_val}, expected {exp_vc}")

    # Verify all 306 directed edges match matrices 1-to-1 and exclude skor_poi_dinamis
    with open(EDGES_CSV, "r", encoding="utf-8", newline="") as f:
        edge_reader = csv.DictReader(f)
        edge_cols = list(edge_reader.fieldnames or [])
        edges = list(edge_reader)

    expected_edge_cols = [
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
    if edge_cols != expected_edge_cols:
        errors.append(f"Unexpected columns in data/ttdp_edges.csv: {edge_cols}")

    if len(edges) != 306:
        errors.append(f"Expected 306 directed edges, got {len(edges)}")

    seen_pairs: set[tuple[int, int]] = set()
    for e in edges:
        u = int(e["from_id"])
        v = int(e["to_id"])
        if u == v or not (0 <= u < 18 and 0 <= v < 18):
            errors.append(f"Invalid edge endpoints ({u}->{v})")
        seen_pairs.add((u, v))

        d_mat = float(dist_rows[u + 1][v + 1])
        t_mat = float(dur_rows[u + 1][v + 1])
        ac_mat = int(accom_rows[u + 1][v + 1])
        vc_mat = int(vcost_rows[u + 1][v + 1])

        if abs(float(e["distance_km"]) - d_mat) > 1e-6 or abs(float(e["duration_min"]) - t_mat) > 1e-6:
            errors.append(f"Edge ({u}->{v}) OSRM distance/duration differs from matrix")
        ac = int(e["biaya_akomodasi_idr"])
        ht = int(e["htm_tujuan_idr"])
        vc = int(e["visit_cost_idr"])
        if ac != ac_mat or ht != htm_by_id[v] or vc != vc_mat or vc != ac + ht:
            errors.append(f"Edge ({u}->{v}) cost mismatch: ac={ac}, ht={ht}, vc={vc}")

    if len(seen_pairs) != 306:
        errors.append(f"Expected 306 unique (from_id, to_id) pairs in edges, got {len(seen_pairs)}")

    # Verify skor_poi formula, data/ahp_saw_detail.csv, and docs/metodologi_skor_poi.md
    if "skor_poi" not in (nodes[0].keys() if nodes else []):
        errors.append("Missing 'skor_poi' column in data/ttdp_nodes.csv")
    else:
        if float(nodes[0]["skor_poi"]) != 0.0:
            errors.append(f"Depot skor_poi must be 0.0, got {nodes[0]['skor_poi']}")
        u_max = max(int(n["jumlah_ulasan_gmaps"]) for n in nodes[1:])
        ln_u_max = math.log1p(u_max)
        for n in nodes[1:]:
            try:
                sc = float(n["skor_poi"])
                r_val = float(n["rating_gmaps"])
                u_val = int(n["jumlah_ulasan_gmaps"])
                exp_sc = round(100.0 * ((2.0 / 3.0) * (r_val / 5.0) + (1.0 / 3.0) * (math.log1p(u_val) / ln_u_max)), 2)
                if not (0.0 < sc <= 100.0) or abs(sc - exp_sc) > 1e-6:
                    errors.append(f"[{n['nama_tempat']}] skor_poi mismatch: got {sc}, expected {exp_sc}")
            except ValueError:
                errors.append(f"[{n['nama_tempat']}] Invalid skor_poi: {n['skor_poi']!r}")

    if not os.path.exists(DETAIL_CSV):
        errors.append("Missing data/ahp_saw_detail.csv")
    else:
        with open(DETAIL_CSV, "r", encoding="utf-8", newline="") as f:
            det_rows = list(csv.DictReader(f))
        if len(det_rows) != 17:
            errors.append(f"Expected 17 rows in data/ahp_saw_detail.csv, got {len(det_rows)}")
        node_score_map = {n["id"]: float(n["skor_poi"]) for n in nodes if "skor_poi" in n}
        for dr in det_rows:
            if abs(float(dr["skor_poi"]) - node_score_map.get(dr["id"], -1.0)) > 1e-6:
                errors.append(f"Score mismatch for id={dr['id']} between nodes and ahp_saw_detail.csv")

    for doc_path in STEP_DOCS:
        if not os.path.exists(doc_path) or os.path.getsize(doc_path) < 300:
            errors.append(f"Missing or incomplete documentation file: {doc_path}")
    for legacy_doc in LEGACY_DOCS:
        if os.path.exists(legacy_doc):
            errors.append(f"Outdated documentation file still exists: {legacy_doc}")

    print("=== TTDP NODES SUMMARY (18 NODES) ===")
    for n in nodes:
        print(
            f"{int(n['id']):02d}. {n['nama_tempat']:40s} | "
            f"HTM=Rp{int(n['htm_idr']):>6,} | Dur={int(n.get('durasi_kunjungan_menit', 0)):>3d}m | "
            f"{n['jam_buka']}-{n['jam_tutup']} | "
            f"({n['latitude']}, {n['longitude']}) | Rating={n['rating_gmaps'] or '-'} | "
            f"Skor={n.get('skor_poi', '-')}"
        )

    d_from_depot = [float(dist_rows[1][j + 1]) for j in range(1, 18)]
    t_from_depot = [float(dur_rows[1][j + 1]) for j in range(1, 18)]
    print(
        f"\nOSRM Stats from Stasiun Solo Balapan (id=0 -> 1..17): "
        f"Dist min={min(d_from_depot):.2f}km, max={max(d_from_depot):.2f}km, avg={sum(d_from_depot)/17:.2f}km | "
        f"Time min={min(t_from_depot):.2f}m, max={max(t_from_depot):.2f}m, avg={sum(t_from_depot)/17:.2f}m"
    )

    if errors:
        print("\nERRORS FOUND:")
        for e in errors:
            print(" -", e)
        return 1

    print("\nALL TTDP CHECKS PASSED (18 nodes, 306 OSRM edges, full matrix & AHP-SAW verification, 0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(verify())
