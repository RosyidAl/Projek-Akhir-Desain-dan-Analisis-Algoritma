"""Varian 1: Greedy-Score — memilih POI layak dengan skor daya tarik S_j tertinggi."""

from __future__ import annotations

from src.core.problem import MCOPInstance, RouteResult
from .base import run_greedy_construct


def _score_heuristic(instance: MCOPInstance, current: int, candidate: int) -> float:
    return instance.pois[candidate].score


def solve_greedy_by_score(instance: MCOPInstance) -> RouteResult:
    return run_greedy_construct(instance, "Greedy-Score", _score_heuristic)


if __name__ == "__main__":
    from src.core.problem import load_instance

    inst = load_instance()
    res = solve_greedy_by_score(inst)
    print(res)
