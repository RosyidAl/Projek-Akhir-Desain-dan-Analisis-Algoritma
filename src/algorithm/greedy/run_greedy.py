"""CLI runner and benchmark for all 4 Greedy variants (pure Python)."""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from src.algorithm.greedy import (
    solve_greedy_by_combined,
    solve_greedy_by_cost,
    solve_greedy_by_score,
    solve_greedy_by_time,
)
from src.core import benchmark_callable, load_instance


def main() -> None:
    instance = load_instance(t_max_min=480.0, b_max_idr=100_000)
    solvers = [
        solve_greedy_by_score,
        solve_greedy_by_time,
        solve_greedy_by_cost,
        solve_greedy_by_combined,
    ]

    print(
        f"Solo MCOP Greedy Benchmark | T_max={instance.t_max_min:.0f} min | "
        f"B_max=Rp{instance.b_max_idr:,}"
    )
    print(
        "Timing protocol: 5 measurements x 1,000 iterations (median/min/max, McGeoch 2012)\n"
    )

    header = (
        f"{'Varian':<16} | {'POI':>3} | {'Skor Z1':>7} | {'Biaya Z2':>10} | "
        f"{'Waktu Z3':>8} | {'Eval':>4} | {'Median (ms)':>11} | {'Min-Max (ms)':>15} | "
        f"{'Mem (KB)':>8} | {'Valid':<5}"
    )
    print(header)
    print("-" * len(header))

    results = []
    for solver in solvers:
        res, report = benchmark_callable(
            lambda s=solver: s(instance),
            measurements=5,
            iterations_per_measurement=1000,
        )
        results.append((res, report))
        print(
            f"{res.algorithm:<16} | {res.n_visited_pois:>3} | {res.total_score:>7.2f} | "
            f"Rp{res.total_cost_idr:>8,} | {res.total_time_min:>6.2f} m | "
            f"{res.evaluations:>4} | {report.median_ms:>11.5f} | "
            f"{report.min_ms:>6.4f}-{report.max_ms:<8.4f} | "
            f"{report.peak_memory_kb:>8.2f} | {'OK' if res.is_valid else 'FAIL':<5}"
        )
        if not res.is_valid:
            for err in res.validation_errors:
                print(f"  [ERROR] {err}")

    print("\nDetail Urutan Rute:")
    for res, _ in results:
        names = " -> ".join(instance.pois[idx].name for idx in res.route)
        print(f"- {res.algorithm:<16} {res.route}")
        print(f"  {names}")


if __name__ == "__main__":
    main()
