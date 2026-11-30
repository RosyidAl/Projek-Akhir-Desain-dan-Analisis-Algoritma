"""Pure-Python data loader, model definition, and route validator for Solo MCOP."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path

DEFAULT_T_MAX_MIN = 480.0
DEFAULT_B_MAX_IDR = 100_000
DEPOT_ID = 0
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = PROJECT_ROOT / "data"


def _to_decimal(value: object) -> Decimal:
    try:
        result = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid numeric value: {value!r}") from exc
    if not result.is_finite():
        raise ValueError(f"Non-finite numeric value: {value!r}")
    return result


def _scale_for(values: list[Decimal]) -> int:
    max_exp = max((max(0, -v.as_tuple().exponent) for v in values), default=0)
    return 10 ** max_exp


@dataclass(frozen=True)
class POI:
    id: int
    name: str
    htm_idr: int
    visit_duration_min: int
    score: float


@dataclass(frozen=True)
class MCOPInstance:
    pois: tuple[POI, ...]
    travel_time_min: tuple[tuple[float, ...], ...]
    accom_cost_idr: tuple[tuple[int, ...], ...]
    visit_cost_idr: tuple[tuple[int, ...], ...]
    t_max_min: float = DEFAULT_T_MAX_MIN
    b_max_idr: int = DEFAULT_B_MAX_IDR
    score_scale: int = 100
    time_scale: int = 100
    scores_scaled: tuple[int, ...] = ()
    visit_duration_scaled: tuple[int, ...] = ()
    travel_time_scaled: tuple[tuple[int, ...], ...] = ()
    t_max_scaled: int = -1

    def __post_init__(self) -> None:
        if not self.scores_scaled:
            score_dec = [_to_decimal(p.score) for p in self.pois]
            score_scale = max(self.score_scale, _scale_for(score_dec))
            object.__setattr__(self, "score_scale", score_scale)
            object.__setattr__(
                self,
                "scores_scaled",
                tuple(int(d * score_scale) for d in score_dec),
            )

        if not self.travel_time_scaled or not self.visit_duration_scaled or self.t_max_scaled < 0:
            time_dec_rows = [
                [_to_decimal(cell) for cell in row] for row in self.travel_time_min
            ]
            visit_dec = [_to_decimal(p.visit_duration_min) for p in self.pois]
            t_max_dec = _to_decimal(self.t_max_min)
            all_time_dec = [d for row in time_dec_rows for d in row] + visit_dec + [t_max_dec]
            time_scale = max(self.time_scale, _scale_for(all_time_dec))
            object.__setattr__(self, "time_scale", time_scale)
            object.__setattr__(
                self,
                "visit_duration_scaled",
                tuple(int(d * time_scale) for d in visit_dec),
            )
            object.__setattr__(
                self,
                "travel_time_scaled",
                tuple(tuple(int(d * time_scale) for d in row) for row in time_dec_rows),
            )
            object.__setattr__(self, "t_max_scaled", int(t_max_dec * time_scale))

    @property
    def n_nodes(self) -> int:
        return len(self.pois)

    @property
    def n_pois(self) -> int:
        return len(self.pois) - 1

    def can_visit_scaled(
        self,
        current: int,
        candidate: int,
        elapsed_time_scaled: int,
        spent_budget: int,
    ) -> bool:
        """Exact integer feasibility lookahead (Eq. 16) without floating-point drift."""
        next_time = (
            elapsed_time_scaled
            + self.travel_time_scaled[current][candidate]
            + self.visit_duration_scaled[candidate]
        )
        if next_time + self.travel_time_scaled[candidate][DEPOT_ID] > self.t_max_scaled:
            return False

        next_budget = spent_budget + self.visit_cost_idr[current][candidate]
        if next_budget + self.accom_cost_idr[candidate][DEPOT_ID] > self.b_max_idr:
            return False

        return True

    def can_visit(
        self,
        current: int,
        candidate: int,
        elapsed_time: float,
        spent_budget: int,
    ) -> bool:
        """Feasibility lookahead (Eq. 16), delegating to exact scaled integer arithmetic."""
        elapsed_scaled = int(round(_to_decimal(elapsed_time) * self.time_scale))
        return self.can_visit_scaled(current, candidate, elapsed_scaled, spent_budget)

    def evaluate_route_scaled(self, route: list[int]) -> tuple[int, int, int]:
        """Return exact scaled (Z1_score_scaled, Z2_total_cost_idr, Z3_time_scaled)."""
        if len(route) < 2:
            return 0, 0, 0

        total_score = 0
        total_cost = 0
        total_time = 0

        for idx in range(len(route) - 1):
            u = route[idx]
            v = route[idx + 1]
            total_cost += self.visit_cost_idr[u][v]
            total_time += self.travel_time_scaled[u][v]
            if v != DEPOT_ID:
                total_score += self.scores_scaled[v]
                total_time += self.visit_duration_scaled[v]

        return total_score, total_cost, total_time

    def evaluate_route(self, route: list[int]) -> tuple[float, int, float]:
        """Return (Z1_total_score, Z2_total_cost_idr, Z3_total_time_min)."""
        z1_scaled, total_cost, z3_scaled = self.evaluate_route_scaled(route)
        return z1_scaled / self.score_scale, total_cost, z3_scaled / self.time_scale

    def validate_route(self, route: list[int]) -> list[str]:
        """Validate a route against MCOP constraints Eq. (11)-(15) using exact integer checks."""
        errors: list[str] = []
        if len(route) < 2:
            return ["Route must have at least 2 nodes (start and end at depot)."]

        if route[0] != DEPOT_ID or route[-1] != DEPOT_ID:
            errors.append(
                f"Eq. (11) violated: route must start and end at depot {DEPOT_ID}."
            )

        visited_pois = route[1:-1]
        seen: set[int] = set()
        for node_id in visited_pois:
            if node_id == DEPOT_ID:
                errors.append("Eq. (11)-(13) violated: depot visited in the middle of route.")
            elif node_id < 1 or node_id >= self.n_nodes:
                errors.append(f"Invalid POI id: {node_id}.")
            elif node_id in seen:
                errors.append(f"Eq. (12) violated: POI {node_id} visited more than once.")
            seen.add(node_id)

        if errors:
            return errors

        _, total_cost, total_time_scaled = self.evaluate_route_scaled(route)
        accom_plus_htm = sum(
            self.accom_cost_idr[route[i]][route[i + 1]] for i in range(len(route) - 1)
        ) + sum(self.pois[p].htm_idr for p in visited_pois)
        if total_cost != accom_plus_htm:
            errors.append(
                f"Cost consistency error: VisitCost sum ({total_cost}) != Ojol+HTM ({accom_plus_htm})."
            )

        if total_time_scaled > self.t_max_scaled:
            total_time = total_time_scaled / self.time_scale
            errors.append(
                f"Eq. (14) violated: total time {total_time:.2f} min > T_max {self.t_max_min:.2f} min."
            )
        if total_cost > self.b_max_idr:
            errors.append(
                f"Eq. (15) violated: total cost Rp{total_cost:,} > B_max Rp{self.b_max_idr:,}."
            )

        return errors


@dataclass
class RouteResult:
    algorithm: str
    route: list[int]
    total_score: float
    total_cost_idr: int
    total_time_min: float
    evaluations: int
    is_valid: bool = True
    validation_errors: list[str] = field(default_factory=list)

    @property
    def n_visited_pois(self) -> int:
        return max(0, len(self.route) - 2)


def _read_decimal_matrix(path: Path) -> list[list[Decimal]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return [[_to_decimal(cell) for cell in row[1:]] for row in rows[1:]]


def _read_int_matrix(path: Path) -> tuple[tuple[int, ...], ...]:
    with path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return tuple(tuple(int(_to_decimal(cell)) for cell in row[1:]) for row in rows[1:])


def load_instance(
    data_dir: Path | str | None = None,
    t_max_min: float = DEFAULT_T_MAX_MIN,
    b_max_idr: int = DEFAULT_B_MAX_IDR,
) -> MCOPInstance:
    """Load the 18-node Solo TTDP dataset into an immutable MCOPInstance with exact scaled integers."""
    base = Path(data_dir) if data_dir is not None else DEFAULT_DATA_DIR

    raw_pois: list[tuple[int, POI, Decimal, Decimal]] = []
    with (base / "ttdp_nodes.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            score_dec = _to_decimal(row["skor_poi"])
            visit_dec = _to_decimal(row["durasi_kunjungan_menit"])
            poi = POI(
                id=int(row["id"]),
                name=row["nama_tempat"],
                htm_idr=int(row["htm_idr"]),
                visit_duration_min=int(visit_dec),
                score=float(score_dec),
            )
            raw_pois.append((poi.id, poi, score_dec, visit_dec))
    raw_pois.sort(key=lambda item: item[0])

    pois = tuple(item[1] for item in raw_pois)
    score_decs = [item[2] for item in raw_pois]
    visit_decs = [item[3] for item in raw_pois]

    travel_time_decs = _read_decimal_matrix(base / "ttdp_duration_matrix_min.csv")
    t_max_dec = _to_decimal(t_max_min)

    score_scale = max(100, _scale_for(score_decs))
    all_time_decs = [d for row in travel_time_decs for d in row] + visit_decs + [t_max_dec]
    time_scale = max(100, _scale_for(all_time_decs))

    scores_scaled = tuple(int(d * score_scale) for d in score_decs)
    visit_duration_scaled = tuple(int(d * time_scale) for d in visit_decs)
    travel_time_scaled = tuple(
        tuple(int(d * time_scale) for d in row) for row in travel_time_decs
    )
    travel_time = tuple(tuple(float(d) for d in row) for row in travel_time_decs)
    t_max_scaled = int(t_max_dec * time_scale)

    accom_cost = _read_int_matrix(base / "ttdp_accom_cost_matrix_idr.csv")
    visit_cost = _read_int_matrix(base / "ttdp_visit_cost_matrix_idr.csv")

    return MCOPInstance(
        pois=pois,
        travel_time_min=travel_time,
        accom_cost_idr=accom_cost,
        visit_cost_idr=visit_cost,
        t_max_min=float(t_max_dec),
        b_max_idr=b_max_idr,
        score_scale=score_scale,
        time_scale=time_scale,
        scores_scaled=scores_scaled,
        visit_duration_scaled=visit_duration_scaled,
        travel_time_scaled=travel_time_scaled,
        t_max_scaled=t_max_scaled,
    )