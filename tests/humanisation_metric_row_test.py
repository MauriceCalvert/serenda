"""Falsifiable tests for the metric-weight table's coverage and its refusals (#0477).

`_metric_weight` read `table.get(metre, {})`, so a metre with no row matched no beat and no
subdivision and EVERY note -- downbeats included -- took the flat off-grid default. The
performance pass then had no metric hierarchy to lean on, silently: a hornpipe humanised
without a metre just "sounds a bit flat". 3/2 was the one reachable metre in that state.

Three things are pinned here. The ROSTER check is the one that earns its place: it reads the
metres a shipped genre can actually draw, out of the same palette sources the resolver uses, so
the NEXT metre the roster gains fails a test instead of rendering flat. The refusals are checked
on the fixtures they must reject.
"""

from pathlib import Path
from typing import Any

import pytest
import yaml

from composition_model.device_schedule_metre_palette import mined_metres
from humanisation.analysis_context_types import PerfNote
from humanisation.analysis_metric import (
    _load_metric_weights, _metre_row, analyze_metric,
)
from planner.peer_rhythm_source import profiled_metres

_ROOT: Path = Path(__file__).resolve().parent.parent
_GENRES: Path = _ROOT / "data" / "genres"
_WEIGHTS: Path = _ROOT / "data" / "humanisation" / "metric_weights.yaml"


def _drawable_metres() -> dict[str, list[str]]:
    """Every metre a shipped genre can be composed in, mapped to the genres that reach it.

    The same two sources `brief_resolver_metre.metre_palette` reads: a genre with a figure pool
    offers that pool intersected with the peer-rhythm profile, less its own `metre_exclude`
    ruling; a genre without one offers its declared metre alone. The CLOSE filter can only
    NARROW that set, so this is the superset a render can reach -- which is what a coverage
    check wants."""
    profiled: set[tuple[int, int]] = set(profiled_metres())
    reach: dict[str, list[str]] = {}
    for path in sorted(_GENRES.glob("*.yaml")):
        genre: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        declared: Any = genre.get("metre")
        # A per-formation exclusion (KB3.4: the prelude's R10 at three voices) is read at its two-voice row, the
        # row this two-voice humanisation table covers.
        written = genre.get("metre_exclude") or []
        excluded: set[tuple[int, int]] = {
            (int(m[0]), int(m[1])) for m in (written["keyboard_2"] if isinstance(written, dict) else written)}
        pool: tuple[tuple[int, int], ...] = mined_metres(
            str(genre.get("schedule_type", "") or ""))
        drawable: tuple[tuple[int, int], ...] = tuple(
            m for m in pool if m in profiled and m not in excluded)
        if not drawable and declared:
            drawable = ((int(declared[0]), int(declared[1])),)
        for metre in drawable:
            reach.setdefault(f"{metre[0]}/{metre[1]}", []).append(path.stem)
    assert reach, f"no genre under {_GENRES} declares or draws a metre"
    return reach


# --------------------------------------------------------------------------- #
# Coverage: the check that catches the NEXT missing row
# --------------------------------------------------------------------------- #
def check_every_drawable_metre_has_a_weight_row() -> None:
    """FALSIFIABLE against the live roster: a metre a genre can draw with no row in
    metric_weights.yaml fails HERE, not silently at render time."""
    table: dict[str, Any] = _load_metric_weights()
    missing: dict[str, list[str]] = {
        metre: genres for metre, genres in _drawable_metres().items() if metre not in table}
    assert not missing, (
        f"metres a shipped genre can draw with no row in {_WEIGHTS}: {missing}. Author the "
        f"Lerdahl & Jackendoff beat hierarchy for each, or every note of those pieces -- "
        f"downbeats included -- is humanised at the flat off-grid default (#0477)")


def check_the_roster_reaches_the_metre_that_had_no_row() -> None:
    """The finding's own case, kept as a live check: 3/2 is genuinely reachable, so the
    coverage test above is exercised by a real metre rather than passing vacuously."""
    assert "3/2" in _drawable_metres(), (
        "no genre draws 3/2 any more; #0477's coverage check now passes without ever "
        "having been exercised by the metre it was written for -- re-point it")


def check_every_row_declares_its_own_bar_duration() -> None:
    """Each row's `bar_duration` must equal its metre's bar length in whole notes. It is the
    value `_metre_row` cross-checks the caller against, so a row that disagrees with its own
    key would put every beat position off its grid."""
    for metre, row in _load_metric_weights().items():
        num, den = (int(x) for x in metre.split("/"))
        assert row["bar_duration"] == pytest.approx(num / den * 4 / 4), (metre, row)


# --------------------------------------------------------------------------- #
# The refusals (must-reject fixtures)
# --------------------------------------------------------------------------- #
def check_a_metre_with_no_row_is_refused() -> None:
    """FALSIFIABLE: the missing row is named, with the rows that do exist, instead of every
    note quietly taking the default weight."""
    table: dict[str, Any] = _load_metric_weights()
    absent: str = next(m for m in ("5/4", "7/8", "11/16") if m not in table)
    with pytest.raises(AssertionError, match="no metric-weight row"):
        _metre_row(metre=absent, table=table, bar_whole=1.25)


def check_a_row_whose_bar_duration_contradicts_the_caller_is_refused() -> None:
    """FALSIFIABLE: a row authored for the wrong bar length is refused rather than absorbed
    -- its beat positions would all miss the grid and read as the default weight."""
    with pytest.raises(AssertionError, match="bar_duration"):
        _metre_row(metre="3/2", table=_load_metric_weights(), bar_whole=0.75)


def check_a_named_metre_is_analysed_with_its_own_hierarchy() -> None:
    """The positive half: 3/2's three minim beats read as primary / weak / slightly stronger,
    its crotchet as a half-beat, and an off-grid note as the default -- not one flat value."""
    bar: float = 1.5
    onsets: tuple[float, ...] = (0.0, 0.5, 1.0, 0.25, 0.0625)
    notes: list[PerfNote] = [
        PerfNote(index=i, pitch=60, onset=o, duration=0.125, voice=0, velocity=64,
                 is_thematic=False)
        for i, o in enumerate(onsets)]
    weights: list[float] = [c.metric_weight for c in analyze_metric(notes, "3/2", bar)]
    assert weights[0] > weights[2] > weights[1], f"3/2 beat hierarchy is flat: {weights}"
    assert weights[3] < weights[1], f"the crotchet outweighs beat 2: {weights}"
    assert len(set(weights)) > 1, f"every 3/2 note took one weight: {weights}"


def check_a_weight_off_the_scale_is_refused() -> None:
    """FALSIFIABLE (2026-09-29): every weight lies on the table's own [0, 1] scale -- above 1 a weak-beat
    lift turns into a lengthening, below 0 the gate can reach zero, and the consort render divides by
    it. Each end is refused; the shipped rows (loaded above) pass."""
    table: dict[str, Any] = _load_metric_weights()
    for bad in (1.5, -0.1):
        row: dict[str, Any] = {**table["3/4"], "beats": {**table["3/4"]["beats"], 0.25: bad}}
        with pytest.raises(AssertionError, match="every weight must be a number"):
            _metre_row(metre="3/4", table={**table, "3/4": row}, bar_whole=0.75)


def check_the_grid_mean_is_the_mean_over_the_notes_own_grid() -> None:
    """The consort render's length reference: the mean weight over the positions onset + k x duration
    inside the bar. 3/4 semiquavers: 12 positions, 1 + 0.4 + 0.5 on the beats, 0.2 x 3 on the quavers,
    0.1 x 6 -> 3.1/12, the same for every semiquaver of the bar. A syncopated 4/4 quaver (on a 16th)
    sees its own off-grid run (all 0.1); a note as long as the bar is its own grid."""
    def means(onsets: tuple[float, ...], duration: float, metre: str, bar: float) -> list[float]:
        notes = [PerfNote(index=i, pitch=60, onset=o, duration=duration, voice=0, velocity=64,
                          is_thematic=False) for i, o in enumerate(onsets)]
        return [c.grid_mean_weight for c in analyze_metric(notes, metre, bar)]
    assert means((0.0, 0.0625, 0.5625), 0.0625, "3/4", 0.75) == pytest.approx([3.1 / 12] * 3)
    assert means((0.0625,), 0.125, "4/4", 1.0) == pytest.approx([0.1])
    assert means((0.0,), 1.0, "4/4", 1.0) == pytest.approx([1.0])


def check_a_row_whose_levels_are_not_mappings_is_refused() -> None:
    """FALSIFIABLE: `beats` and `subdivisions` are position -> weight mappings; a list in either place is
    refused at the row read, before any weight is looked up."""
    table: dict[str, Any] = _load_metric_weights()
    for field in ("beats", "subdivisions"):
        row: dict[str, Any] = {**table["3/4"], field: [1.0, 0.4, 0.5]}
        with pytest.raises(AssertionError):
            _metre_row(metre="3/4", table={**table, "3/4": row}, bar_whole=0.75)


def check_a_note_with_no_duration_has_no_grid() -> None:
    """FALSIFIABLE: the grid mean needs the note's written length; a zero-length note is refused."""
    notes = [PerfNote(index=0, pitch=60, onset=0.0, duration=0.0, voice=0, velocity=64, is_thematic=False)]
    with pytest.raises(AssertionError, match="has no grid"):
        analyze_metric(notes, "3/4", 0.75)
