"""Runner CLI dan benchmark Brute Force (Python murni)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from src.algorithm.brute_force import solve_brute_force_with_stats
from src.core import benchmark_callable, load_instance

T_MAX_SET = (300.0, 360.0, 420.0)
B_MAX_SET = (50_000, 75_000, 100_000)
N_SET = (6, 8, 10, 12, 15, 17)

HEADER = (
    f"{'T_max':>5} | {'B_max':>8} | {'n':>2} | {'POI':>3} | {'Skor Z1':>7} | {'Biaya Z2':>10} | "
    f"{'Waktu Z3':>8} | {'Rute parsial':>12} | {'Cek Eq.16':>11} | "
    f"{'Median (ms)':>11} | {'Min-Max (ms)':>17} | {'Mem (KB)':>9} | {'Valid':<5}"
)


def run_case(t_max: float, b_max: int, n: int, measurements: int, show_route: bool = False):
    instance = load_instance(t_max_min=t_max, b_max_idr=b_max)
    (res, stats), report = benchmark_callable(
        lambda: solve_brute_force_with_stats(instance, n),
        measurements=measurements,
        iterations_per_measurement=1,
    )
    print(
        f"{t_max:>5.0f} | {b_max:>8,} | {n:>2} | {res.n_visited_pois:>3} | {res.total_score:>7.2f} | "
        f"Rp{res.total_cost_idr:>8,} | {res.total_time_min:>6.2f} m | {stats.partial_routes:>12,} | "
        f"{stats.feasibility_checks:>11,} | {report.median_ms:>11.2f} | "
        f"{report.min_ms:>8.2f}-{report.max_ms:<8.2f} | {report.peak_memory_kb:>9.2f} | "
        f"{'OK' if res.is_valid else 'FAIL':<5}"
    )
    for err in res.validation_errors:
        print(f"  [ERROR] {err}")
    if show_route:
        names = " -> ".join(instance.pois[i].name for i in res.route)
        print(f"\nRute optimal: {res.route}\n  {names}")
    return res, stats, report


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Brute Force untuk MCOP wisata Solo")
    parser.add_argument("--scenarios", action="store_true", help="jalankan 9 skenario T_max x B_max (n=17)")
    parser.add_argument("--scalability", action="store_true", help="jalankan uji skalabilitas n=6..17")
    parser.add_argument("--measurements", type=int, default=3, help="jumlah pengukuran waktu")
    args = parser.parse_args()

    print("Benchmark Brute Force MCOP Wisata Solo (DFS + pemangkasan)")
    print(f"Protokol waktu: {args.measurements} pengukuran x 1 iterasi (median/min/max)\n")
    print(HEADER)
    print("-" * len(HEADER))

    if args.scenarios:
        for t in T_MAX_SET:
            for b in B_MAX_SET:
                run_case(t, b, 17, args.measurements)
    elif args.scalability:
        for n in N_SET:
            run_case(480.0, 100_000, n, args.measurements)
    else:
        run_case(480.0, 100_000, 17, args.measurements, show_route=True)


if __name__ == "__main__":
    main()
