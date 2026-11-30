"""Exact subset dynamic programming (Held-Karp adaptation) for TTDP/MCOP.

Standard library only. Run with --help. No opening-hour constraints are modeled.
Each (visited mask, last POI) retains a Pareto frontier of (cost, time).
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter


def number(value):
    try:
        result = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"Angka tidak valid: {value!r}") from exc
    if not result.is_finite() or result < 0:
        raise ValueError(f"Angka harus terhingga dan nonnegatif: {value!r}")
    return result


def scale_for(values):
    return 10 ** max((max(0, -v.as_tuple().exponent) for v in values), default=0)


def integer(value):
    result = number(value)
    if result != result.to_integral_value():
        raise ValueError(f"Harus berupa bilangan bulat: {value}")
    return int(result)


@dataclass
class Problem:
    ids: list[int]  # depot first, then selected candidate IDs
    names: list[str]
    scores: list[int]
    visits: list[int]
    tickets: list[int]
    costs: list[list[int]]
    times: list[list[int]]
    score_scale: int
    time_scale: int
    budget: int
    time_limit: int


def read_matrix(path, node_ids, convert):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    if not rows or rows[0][0] != "id":
        raise ValueError(f"Header matriks harus dimulai dengan id: {path}")
    columns = [int(v) for v in rows[0][1:]]
    if len(set(columns)) != len(columns) or set(columns) != set(node_ids):
        raise ValueError(f"ID kolom matriks tidak cocok dengan nodes: {path}")
    result = {}
    for row in rows[1:]:
        if len(row) != len(columns) + 1:
            raise ValueError(f"Jumlah kolom tidak konsisten: {path}")
        row_id = int(row[0])
        if row_id in result:
            raise ValueError(f"ID baris duplikat: {path}")
        result[row_id] = dict(zip(columns, map(convert, row[1:])))
    if set(result) != set(node_ids):
        raise ValueError(f"ID baris matriks tidak cocok dengan nodes: {path}")
    if any(result[i][i] != 0 for i in node_ids):
        raise ValueError(f"Diagonal matriks harus nol: {path}")
    return result


def load_problem(data_dir, budget, max_minutes, poi_ids=None):
    data_dir = Path(data_dir)
    with (data_dir / "ttdp_nodes.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"id", "nama_tempat", "skor_poi", "durasi_kunjungan_menit", "htm_idr"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Kolom nodes yang diperlukan: {sorted(required)}")
        rows = list(reader)
    nodes = {int(r["id"]): r for r in rows}
    if len(nodes) != len(rows) or 0 not in nodes:
        raise ValueError("ID nodes harus unik dan depot ID 0 harus tersedia")
    all_ids = sorted(nodes)
    costs = read_matrix(data_dir / "ttdp_visit_cost_matrix_idr.csv", all_ids, integer)
    times = read_matrix(data_dir / "ttdp_duration_matrix_min.csv", all_ids, number)
    scores = {i: number(nodes[i]["skor_poi"]) for i in all_ids}
    visits = {i: number(nodes[i]["durasi_kunjungan_menit"]) for i in all_ids}
    tickets = {i: integer(nodes[i]["htm_idr"]) for i in all_ids}
    if scores[0] != 0 or visits[0] != 0 or tickets[0] != 0:
        raise ValueError("Skor, durasi singgah, dan HTM depot harus nol")
    if any(costs[i][j] < tickets[j] for i in all_ids for j in all_ids if i != j):
        raise ValueError("Visit Cost harus sudah mencakup HTM tujuan")
    candidates = sorted(i for i in all_ids if i != 0) if poi_ids is None else list(poi_ids)
    if len(set(candidates)) != len(candidates) or any(i == 0 or i not in nodes for i in candidates):
        raise ValueError("--poi-ids harus unik, tersedia dalam nodes, dan tidak mencakup depot 0")
    selected = [0] + candidates
    max_minutes = number(max_minutes)
    time_scale = scale_for(list(visits.values()) + [v for row in times.values() for v in row.values()] + [max_minutes])
    score_scale = scale_for(scores.values())
    return Problem(
        ids=selected, names=[nodes[i]["nama_tempat"] for i in selected],
        scores=[int(scores[i] * score_scale) for i in selected],
        visits=[int(visits[i] * time_scale) for i in selected],
        tickets=[tickets[i] for i in selected],
        costs=[[costs[i][j] for j in selected] for i in selected],
        times=[[int(times[i][j] * time_scale) for j in selected] for i in selected],
        score_scale=score_scale, time_scale=time_scale,
        budget=integer(budget), time_limit=int(max_minutes * time_scale),
    )


# Paths contain internal matrix indices. Equal-resource paths are equivalent for
# the objective; retaining the first makes the result reproducible.
@dataclass(frozen=True, slots=True)
class Label:
    cost: int
    time: int
    path: tuple[int, ...]


def add_label(frontier, candidate):
    """Keep costs increasing and times strictly decreasing (exact dominance)."""
    lo, hi = 0, len(frontier)
    while lo < hi:
        mid = (lo + hi) // 2
        if frontier[mid].cost < candidate.cost:
            lo = mid + 1
        else:
            hi = mid
    pos = lo
    if pos and frontier[pos - 1].time <= candidate.time:
        return False
    if pos < len(frontier) and frontier[pos].cost == candidate.cost and frontier[pos].time <= candidate.time:
        return False
    end = pos
    while end < len(frontier) and frontier[end].time >= candidate.time:
        end += 1
    frontier[pos:end] = [candidate]
    return True


def shortest_return_bounds(matrix):
    """Admissible bounds even for nonmetric, directed matrices.

    Intermediate nodes incur no visit duration in these lower bounds. Using
    direct return as a pruning bound would be unsafe for nonmetric inputs.
    """
    dist = [row[:] for row in matrix]
    n = len(dist)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
    return [dist[i][0] for i in range(n)]


def solve(problem):
    p = problem
    started = perf_counter()
    n = len(p.ids) - 1
    return_cost_lb = shortest_return_bounds(p.costs)
    return_time_lb = shortest_return_bounds(p.times)
    layer = {(0, 0): [Label(0, 0, (0,))]}
    mask_scores = {0: 0}
    best_key = None
    best_label = None
    best_score = 0
    attempted = 0
    retained = 1
    peak_frontier = 1
    peak_layer_labels = 1
    layer_stats = []
    for depth in range(n + 1):
        next_layer = {}
        label_count = sum(map(len, layer.values()))
        layer_stats.append({"visited_count": depth, "states": len(layer), "labels": label_count})
        for (mask, last), frontier in layer.items():
            score = mask_scores[mask]
            for label in frontier:
                # A valid tour must visit at least one POI (per depot constraints).
                final_cost = label.cost + p.costs[last][0]
                final_time = label.time + p.times[last][0]
                if mask and final_cost <= p.budget and final_time <= p.time_limit:
                    key = (-score, final_cost, final_time)
                    if best_key is None or key < best_key:
                        best_key = key
                        best_label = Label(final_cost, final_time, label.path + (0,))
                        best_score = score
                remaining = ((1 << n) - 1) ^ mask
                while remaining:
                    bit = remaining & -remaining
                    remaining ^= bit
                    nxt = bit.bit_length()
                    attempted += 1
                    cost = label.cost + p.costs[last][nxt]
                    time = label.time + p.times[last][nxt] + p.visits[nxt]
                    if cost + return_cost_lb[nxt] > p.budget or time + return_time_lb[nxt] > p.time_limit:
                        continue
                    new_mask = mask | bit
                    mask_scores[new_mask] = score + p.scores[nxt]
                    bucket = next_layer.setdefault((new_mask, nxt), [])
                    if add_label(bucket, Label(cost, time, label.path + (nxt,))):
                        retained += 1
                        peak_frontier = max(peak_frontier, len(bucket))
        next_count = sum(map(len, next_layer.values()))
        # Both consecutive layers coexist while transitions are computed.
        peak_layer_labels = max(peak_layer_labels, label_count + next_count)
        if not next_layer:
            break
        layer = next_layer
    result = {
        "algorithm": "Held-Karp adaptation for MCOP with Pareto labels",
        "status": "optimal" if best_label else "infeasible",
        "optimal_for": "Input rounded values; total time/budget constraints; no time windows",
        "objective_order": ["max_score", "min_cost", "min_time"],
        "budget_idr": p.budget, "max_minutes": p.time_limit / p.time_scale,
        "candidate_ids": p.ids[1:],
        "runtime_seconds": perf_counter() - started,
        "stats": {"attempted_extensions": attempted, "accepted_labels_including_replacements": retained,
                  "max_labels_per_state": peak_frontier, "peak_labels_in_adjacent_layers": peak_layer_labels,
                  "layers": layer_stats},
        "route_ids": [], "route_names": [], "selected_poi_ids": [], "poi_count": 0,
        "total_score": None, "total_cost_idr": None, "total_duration_min": None,
        "legs": [],
    }
    if best_label:
        route = best_label.path
        legs = []
        for i, j in zip(route, route[1:]):
            legs.append({"from_id": p.ids[i], "to_id": p.ids[j],
                         "travel_min": p.times[i][j] / p.time_scale,
                         "visit_min": p.visits[j] / p.time_scale,
                         "transport_cost_idr": p.costs[i][j] - p.tickets[j],
                         "ticket_idr": p.tickets[j], "visit_cost_idr": p.costs[i][j]})
        result.update(route_ids=[p.ids[i] for i in route], route_names=[p.names[i] for i in route],
                      selected_poi_ids=[p.ids[i] for i in route[1:-1]], poi_count=len(route) - 2,
                      total_score=best_score / p.score_scale, total_cost_idr=best_label.cost,
                      total_duration_min=best_label.time / p.time_scale,
                      total_travel_min=sum(p.times[i][j] for i, j in zip(route, route[1:])) / p.time_scale,
                      total_visit_min=sum(p.visits[i] for i in route[1:-1]) / p.time_scale,
                      legs=legs)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True, help="Folder containing the three CSV inputs")
    parser.add_argument("--budget", required=True, type=integer, help="Budget in whole Rupiah, e.g. 100000")
    parser.add_argument("--max-minutes", required=True, type=number, help="Total travel + visit time limit")
    parser.add_argument("--poi-ids", help="Optional comma-separated candidate IDs, e.g. 1,2,3,4,5")
    parser.add_argument("--output", type=Path, help="Optional JSON output path")
    args = parser.parse_args()
    try:
        ids = None if args.poi_ids is None else [int(i.strip()) for i in args.poi_ids.split(",")]
        problem = load_problem(args.data_dir, args.budget, args.max_minutes, ids)
        result = solve(problem)
        result["input_sha256"] = {name: sha256((args.data_dir / name).read_bytes()).hexdigest()
                                  for name in ("ttdp_nodes.csv", "ttdp_visit_cost_matrix_idr.csv", "ttdp_duration_matrix_min.csv")}
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, KeyError, csv.Error) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
