"""Varian 3: Greedy-Cost — memilih POI layak dengan rasio S_j / VC_ij tertinggi."""

from __future__ import annotations

from src.core.problem import MCOPInstance, RouteResult
from .base import run_greedy_construct


def _cost_ratio_heuristic(instance: MCOPInstance, current: int, candidate: int) -> float:
    visit_cost = instance.visit_cost_idr[current][candidate]
    return instance.pois[candidate].score / visit_cost


def solve_greedy_by_cost(instance: MCOPInstance) -> RouteResult:
    return run_greedy_construct(instance, "Greedy-Cost", _cost_ratio_heuristic)


if __name__ == "__main__":
    from src.core.problem import load_instance

    inst = load_instance()
    res = solve_greedy_by_cost(inst)
    print(res)
