"""The register ledger's REACH BOUNDS by voice (stage KB3.8b, `output/nvoice_parts/kb3/design_kb38a_rev.md`;
`prelude_voices_s2_plan.md` S2.13 `register_rank_bounds`, re-keyed by row since the parts core's K7): voice -> event
kind -> bound, the M4-mined seam reach a `reach` row is held to (S12.2 B.4).

- A 2-row artefact's bounds are CORPUS-WIDE by kind (`reach_bounds`): every voice reads the one table, as before.
- A 3-row artefact's are PER ROW (`RegisterArtefact.row_seam_bounds`): each voice reads its part's row, the part's
  `artefact_row` home naming it. A kind the row did not measure (n 0, a null p99) or does not trust falls to the
  row's own continuation reach, the rule `reach_bounds` states for an untrusted corpus-wide kind; `entry` is the
  continuation reach and `exchange` never under it, as there.

Pure; no RNG.
"""
from collections.abc import Mapping

from common.domain import Scoring
from planner.register_frame_load import RegisterArtefact, SeamBound

ReachBounds = Mapping[int, Mapping[str, int]]   # voice -> event kind -> bound (semitones)


def reach_bounds_by_voice(*, artefact: RegisterArtefact, scoring: Scoring) -> dict[int, dict[str, int]]:
    """Every scored voice's reach bounds (module docstring)."""
    if not artefact.row_seam_bounds:
        shared = reach_bounds(bounds=artefact.seam_bounds, source=artefact.slice_name)
        return {voice: dict(shared) for voice in scoring.assignments}
    assert scoring.formation is not None, (
        f"{artefact.slice_name}: per-row reach bounds are read by each part's artefact row, and the scoring carries "
        f"no formation to name it -- score the piece from its formation")
    rows = {i: p.home.row for i, p in enumerate(scoring.formation.parts)}
    assert set(scoring.assignments) <= set(rows) and all(rows[v] in artefact.row_seam_bounds
                                                        for v in scoring.assignments), (
        f"{artefact.slice_name}: voices {sorted(scoring.assignments)} read rows "
        f"{[rows.get(v) for v in sorted(scoring.assignments)]}, the artefact bounds rows {sorted(artefact.row_seam_bounds)}")
    return {voice: reach_bounds(bounds=artefact.row_seam_bounds[rows[voice]], source=f"{artefact.slice_name} "
                                f"row {rows[voice]}") for voice in scoring.assignments}


def reach_bounds(*, bounds: Mapping[str, SeamBound], source: str) -> dict[str, int]:
    """One table's per-kind reach bounds (S12.2 B.4): continuation/sequence_walk/gather from their p99; entry the
    continuation reach (an entering line moves its register about as far as a continuing one, and the entry seam has
    no mined tail of its own); exchange never under the continuation floor. A kind that is untrusted -- or, in a per-
    row table, unmeasured (n 0, null p99) -- falls to the continuation p99. The continuation itself must be measured:
    it is every fallback."""
    cont_bound = bounds["continuation"]
    assert cont_bound.p99 is not None and cont_bound.trusted, (
        f"{source}: the continuation seam reach is {cont_bound} -- it is every other kind's fallback, so it must be "
        f"measured and trusted; re-mine the artefact")
    cont = round(cont_bound.p99)
    return {"continuation": cont, "sequence_walk": _p99_or_robust(bounds["sequence_walk"], cont),
            "gather": _p99_or_robust(bounds["gather"], cont), "entry": cont,
            "exchange": cont if bounds["exchange"].p99 is None else max(round(bounds["exchange"].p99), cont)}


def _p99_or_robust(bound: SeamBound, cont: int) -> int:
    """B.4: a kind's own p99 only when it is measured and trusted; else the continuation reach."""
    return round(bound.p99) if bound.trusted and bound.p99 is not None else cont
