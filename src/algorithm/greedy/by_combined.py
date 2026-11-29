"""Varian 4: Greedy-Combined — rasio skor terhadap proporsi konsumsi waktu dan biaya."""

from __future__ import annotations

from src.core.problem import MCOPInstance, RouteResult
from .base import run_greedy_construct


def _combined_ratio_heuristic(
    instance: MCOPInstance,
    current: int,
    candidate: int,
) -> float:
    step_time = (
        instance.travel_time_min[current][candidate]
        + instance.pois[candidate].visit_duration_min
    )
    visit_cost = instance.visit_cost_idr[current][candidate]
    normalized_consumption = (step_time / instance.t_max_min) + (
        visit_cost / instance.b_max_idr
    )
    return instance.pois[candidate].score / normalized_consumption


def solve_greedy_by_combined(instance: MCOPInstance) -> RouteResult:
    return run_greedy_construct(instance, "Greedy-Combined", _combined_ratio_heuristic)


if __name__ == "__main__":
    from src.core.problem import load_instance

    inst = load_instance()
    res = solve_greedy_by_combined(inst)
    print(res)
