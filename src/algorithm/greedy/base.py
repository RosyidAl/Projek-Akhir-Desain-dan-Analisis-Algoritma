"""Shared constructive Greedy engine for Solo MCOP (pure Python)."""

from __future__ import annotations

from typing import Callable

from src.core.problem import DEPOT_ID, MCOPInstance, RouteResult

HeuristicFn = Callable[[MCOPInstance, int, int], float]


def run_greedy_construct(
    instance: MCOPInstance,
    name: str,
    heuristic_fn: HeuristicFn,
) -> RouteResult:
    """Build a single MCOP tour greedily using lookahead Eq. (16)."""
    visited = [False] * instance.n_nodes
    visited[DEPOT_ID] = True

    route = [DEPOT_ID]
    current = DEPOT_ID
    elapsed_time = 0.0
    spent_budget = 0
    evaluations = 0

    while True:
        best_candidate = -1
        best_key: tuple[float, float, int, float, int] | None = None

        for candidate in range(1, instance.n_nodes):
            if visited[candidate]:
                continue
            evaluations += 1
            if not instance.can_visit(current, candidate, elapsed_time, spent_budget):
                continue

            priority = heuristic_fn(instance, current, candidate)
            step_time = (
                instance.travel_time_min[current][candidate]
                + instance.pois[candidate].visit_duration_min
            )
            step_cost = instance.visit_cost_idr[current][candidate]

            # Deterministic tie-breaker: higher heuristic, higher score, lower cost, lower time, lower id
            key = (
                priority,
                instance.pois[candidate].score,
                -step_cost,
                -step_time,
                -candidate,
            )
            if best_key is None or key > best_key:
                best_key = key
                best_candidate = candidate

        if best_candidate == -1:
            break

        elapsed_time += (
            instance.travel_time_min[current][best_candidate]
            + instance.pois[best_candidate].visit_duration_min
        )
        spent_budget += instance.visit_cost_idr[current][best_candidate]
        visited[best_candidate] = True
        route.append(best_candidate)
        current = best_candidate

    route.append(DEPOT_ID)

    total_score, total_cost, total_time = instance.evaluate_route(route)
    errors = instance.validate_route(route)

    return RouteResult(
        algorithm=name,
        route=route,
        total_score=total_score,
        total_cost_idr=total_cost,
        total_time_min=total_time,
        evaluations=evaluations,
        is_valid=(len(errors) == 0),
        validation_errors=errors,
    )
