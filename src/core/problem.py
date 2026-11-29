"""Pure-Python data loader, model definition, and route validator for Solo MCOP."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_T_MAX_MIN = 480.0
DEFAULT_B_MAX_IDR = 100_000
DEPOT_ID = 0
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = PROJECT_ROOT / "data"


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

    @property
    def n_nodes(self) -> int:
        return len(self.pois)

    @property
    def n_pois(self) -> int:
        return len(self.pois) - 1

    def can_visit(
        self,
        current: int,
        candidate: int,
        elapsed_time: float,
        spent_budget: int,
    ) -> bool:
        """Feasibility lookahead (Eq. 16): enough time and budget to visit and return to depot."""
        next_time = (
            elapsed_time
            + self.travel_time_min[current][candidate]
            + self.pois[candidate].visit_duration_min
        )
        if next_time + self.travel_time_min[candidate][DEPOT_ID] > self.t_max_min + 1e-9:
            return False

        next_budget = spent_budget + self.visit_cost_idr[current][candidate]
        if next_budget + self.accom_cost_idr[candidate][DEPOT_ID] > self.b_max_idr:
            return False

        return True

    def evaluate_route(self, route: list[int]) -> tuple[float, int, float]:
        """Return (Z1_total_score, Z2_total_cost_idr, Z3_total_time_min)."""
        if len(route) < 2:
            return 0.0, 0, 0.0

        total_score = 0.0
        total_cost = 0
        total_time = 0.0

        for idx in range(len(route) - 1):
            u = route[idx]
            v = route[idx + 1]
            total_cost += self.visit_cost_idr[u][v]
            total_time += self.travel_time_min[u][v]
            if v != DEPOT_ID:
                total_score += self.pois[v].score
                total_time += self.pois[v].visit_duration_min

        return round(total_score, 2), total_cost, round(total_time, 2)

    def validate_route(self, route: list[int]) -> list[str]:
        """Validate a route against MCOP constraints Eq. (11)-(15)."""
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

        _, total_cost, total_time = self.evaluate_route(route)
        accom_plus_htm = sum(
            self.accom_cost_idr[route[i]][route[i + 1]] for i in range(len(route) - 1)
        ) + sum(self.pois[p].htm_idr for p in visited_pois)
        if total_cost != accom_plus_htm:
            errors.append(
                f"Cost consistency error: VisitCost sum ({total_cost}) != Ojol+HTM ({accom_plus_htm})."
            )

        if total_time > self.t_max_min + 1e-9:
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


def _read_float_matrix(path: Path) -> tuple[tuple[float, ...], ...]:
    with path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return tuple(tuple(float(cell) for cell in row[1:]) for row in rows[1:])


def _read_int_matrix(path: Path) -> tuple[tuple[int, ...], ...]:
    with path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return tuple(tuple(int(round(float(cell))) for cell in row[1:]) for row in rows[1:])


def load_instance(
    data_dir: Path | str | None = None,
    t_max_min: float = DEFAULT_T_MAX_MIN,
    b_max_idr: int = DEFAULT_B_MAX_IDR,
) -> MCOPInstance:
    """Load the 18-node Solo TTDP dataset into an immutable MCOPInstance."""
    base = Path(data_dir) if data_dir is not None else DEFAULT_DATA_DIR

    pois: list[POI] = []
    with (base / "ttdp_nodes.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            pois.append(
                POI(
                    id=int(row["id"]),
                    name=row["nama_tempat"],
                    htm_idr=int(row["htm_idr"]),
                    visit_duration_min=int(row["durasi_kunjungan_menit"]),
                    score=float(row["skor_poi"]),
                )
            )
    pois.sort(key=lambda p: p.id)

    travel_time = _read_float_matrix(base / "ttdp_duration_matrix_min.csv")
    accom_cost = _read_int_matrix(base / "ttdp_accom_cost_matrix_idr.csv")
    visit_cost = _read_int_matrix(base / "ttdp_visit_cost_matrix_idr.csv")

    return MCOPInstance(
        pois=tuple(pois),
        travel_time_min=travel_time,
        accom_cost_idr=accom_cost,
        visit_cost_idr=visit_cost,
        t_max_min=t_max_min,
        b_max_idr=b_max_idr,
    )
