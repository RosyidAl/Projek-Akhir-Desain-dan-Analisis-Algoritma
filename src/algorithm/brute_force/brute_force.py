"""Penyelesai Brute Force eksak (DFS dengan pemangkasan kelayakan) untuk MCOP wisata Solo (Python murni)."""

from __future__ import annotations

from dataclasses import dataclass

from src.core.problem import DEPOT_ID, MCOPInstance, RouteResult

ALGORITHM_NAME = "Brute-Force"


@dataclass
class BruteForceStats:
    feasibility_checks: int = 0
    partial_routes: int = 0
    pruned_branches: int = 0
    max_depth: int = 0


def _key(score_scaled: int, cost: int, time_scaled: int) -> tuple[int, int, int]:
    """Kunci perbandingan eksak: skor lebih tinggi, lalu biaya lebih rendah, lalu waktu lebih singkat."""
    return (score_scaled, -cost, -time_scaled)


def solve_brute_force_with_stats(
    instance: MCOPInstance,
    n_pois: int | None = None,
) -> tuple[RouteResult, BruteForceStats]:
    """Telusuri semua rute layak (pemangkasan Eq. 16) dan kembalikan rute optimal."""
    total = instance.n_pois
    n = total if n_pois is None else n_pois
    if not 0 <= n <= total:
        raise ValueError(f"n_pois harus di antara 0 dan {total}, diberikan {n_pois}.")

    candidates = list(range(1, n + 1))
    tt = instance.travel_time_scaled
    vd = instance.visit_duration_scaled
    scores = instance.scores_scaled
    visit = instance.visit_cost_idr
    stats = BruteForceStats()

    visited = [False] * instance.n_nodes
    path: list[int] = [DEPOT_ID]
    best_route: list[int] = [DEPOT_ID, DEPOT_ID]
    best_key = _key(0, visit[DEPOT_ID][DEPOT_ID], 0)

    def dfs(current: int, elapsed_scaled: int, spent: int, score_scaled: int) -> None:
        nonlocal best_key, best_route
        for cand in candidates:
            if visited[cand]:
                continue
            stats.feasibility_checks += 1
            if not instance.can_visit_scaled(current, cand, elapsed_scaled, spent):
                stats.pruned_branches += 1
                continue

            new_elapsed = elapsed_scaled + tt[current][cand] + vd[cand]
            new_spent = spent + visit[current][cand]
            new_score = score_scaled + scores[cand]

            visited[cand] = True
            path.append(cand)
            stats.partial_routes += 1
            stats.max_depth = max(stats.max_depth, len(path) - 1)

            k = _key(
                new_score,
                new_spent + visit[cand][DEPOT_ID],
                new_elapsed + tt[cand][DEPOT_ID],
            )
            if k > best_key:
                best_key = k
                best_route = path + [DEPOT_ID]

            dfs(cand, new_elapsed, new_spent, new_score)

            path.pop()
            visited[cand] = False

    dfs(DEPOT_ID, 0, 0, 0)

    total_score, total_cost, total_time = instance.evaluate_route(best_route)
    errors = instance.validate_route(best_route)
    result = RouteResult(
        algorithm=ALGORITHM_NAME,
        route=best_route,
        total_score=total_score,
        total_cost_idr=total_cost,
        total_time_min=total_time,
        evaluations=stats.partial_routes,
        is_valid=(len(errors) == 0),
        validation_errors=errors,
    )
    return result, stats


def solve_brute_force(instance: MCOPInstance, n_pois: int | None = None) -> RouteResult:
    return solve_brute_force_with_stats(instance, n_pois)[0]