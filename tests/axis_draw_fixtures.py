"""A synthetic planner-axes artefact, built to order for the S14.3 fixtures.

Lifted into its own module for M008, the convention `tests/annotation_fixtures.py`
already sets. Nothing here reads the corpus: every value is chosen to make ONE validation
rule falsifiable, never to resemble real Bach.
"""

_AXES: list[dict] = [
    {"name": "lead_upper", "kind": "probability", "draw": "blend", "condition": "",
     "lo": 0.0, "hi": 1.0},
    {"name": "lead_lower", "kind": "probability", "draw": "blend", "condition": "",
     "lo": 0.0, "hi": 1.0},
    {"name": "lead_equal", "kind": "probability", "draw": "blend", "condition": "",
     "lo": 0.0, "hi": 1.0},
    {"name": "density_centre", "kind": "curve", "draw": "blend", "condition": "",
     "lo": 4.0, "hi": 48.0},
    {"name": "surface_rhythm", "kind": "distribution", "draw": "blend",
     "condition": "metre", "lo": 0.0, "hi": 4.0},
    {"name": "upper_lower_ratio", "kind": "scalar", "draw": "fixed", "condition": "",
     "lo": 2.27, "hi": 2.27},
]

_MULTIPLIERS: dict[str, dict[str, float]] = {
    "opening":              {"upper": 1.00, "lower": 1.00, "equal": 0.83},
    "baseline":             {"upper": 1.00, "lower": 1.00, "equal": 1.00},
    "pre_interior_cadence": {"upper": 1.00, "lower": 0.84, "equal": 1.00},
    "at_interior_cadence":  {"upper": 1.00, "lower": 0.62, "equal": 1.00},
    "pre_close":            {"upper": 1.06, "lower": 0.76, "equal": 1.00},
    "in_cadence":           {"upper": 1.00, "lower": 1.00, "equal": 1.00},
    "penultimate":          {"upper": 1.20, "lower": 0.57, "equal": 1.00},
    "final":                {"upper": 0.81, "lower": 0.83, "equal": 2.17},
}


def movement(*, movement_id: int, work: str, metre: tuple[int, int] = (4, 4),
             upper: float = 0.60, surface: float = 0.58,
             density: float = 17.7) -> dict:
    """One row whose three lead rates sum to 1, as every mined row does."""
    return {"movement_id": movement_id, "work": work, "metre": [metre[0], metre[1]],
            "vector": [upper, 1.0 - upper - 0.10, 0.10, density, surface, 2.27]}


def rows(*, n: int = 16, works: int = 4, metre: tuple[int, int] = (4, 4),
         surface: float = 0.58) -> list[dict]:
    """*n* rows spread over *works* distinct works, so the quote gate can succeed."""
    spread: list[float] = [0.40 + 0.02 * (i % 10) for i in range(n)]
    names: list[str] = [f"BWV{800 + i % works}" for i in range(n)]
    return [movement(movement_id=i, work=names[i], metre=metre, upper=spread[i],
                     surface=surface)
            for i in range(n)]


def artefact(*, movements: list[dict] | None = None, axes: list[dict] | None = None,
             autocorrelation: dict[str, float] | None = None,
             within_sd: dict[str, float] | None = None,
             population: int | None = None) -> dict:
    """A valid artefact by default; each keyword breaks exactly one rule."""
    rows_ = rows() if movements is None else movements
    return {
        "meta": {"slice": "testslice", "population": len(rows_) if population is None
                 else population,
                 "corpus": {"schema": "canonical", "db_label": "canonical.db",
                            "derivations": ["load@2.0.0@2026-08-03T17:58:17"]}},
        "axes": _AXES if axes is None else axes,
        "movements": rows_,
        "context_multipliers": _MULTIPLIERS,
        "autocorrelation": {"lead_upper": 0.0, "lead_lower": 0.0, "lead_equal": 0.0,
                            "density_centre": 0.18} if autocorrelation is None
        else autocorrelation,
        "within_sd": {"density_centre": 4.76} if within_sd is None else within_sd,
    }
