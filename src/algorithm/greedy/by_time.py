"""Varian 2: Greedy-Time — memilih POI layak dengan rasio S_j / (t_ij + c_j) tertinggi."""

from __future__ import annotations

from src.core.problem import MCOPInstance, RouteResult
from .base import run_greedy_construct


def _time_ratio_heuristic(instance: MCOPInstance, current: int, candidate: int) -> float:
    step_time = (
        instance.travel_time_min[current][candidate]
        + instance.pois[candidate].visit_duration_min
    )
    return instance.pois[candidate].score / step_time


def solve_greedy_by_time(instance: MCOPInstance) -> RouteResult:
    return run_greedy_construct(instance, "Greedy-Time", _time_ratio_heuristic)


if __name__ == "__main__":
    from src.core.problem import load_instance

    inst = load_instance()
    res = solve_greedy_by_time(inst)
    print(res)
