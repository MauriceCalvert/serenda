"""Where a device-schedule piece's invariant cell comes from -- the MINED cell vocabulary.

A device-schedule cell is a FIGURE -- harmony-master, tiled -- drawn from a mined cell vocabulary
(`data/grammars/device_schedule/<schedule_type>_cells.yaml`): each entry is a source movement's
invariant cell, rhythm + contour, spin-capable by PROVENANCE (the source demonstrably tiled it).
`motion_preludes_cells.yaml` is PROMOTED from the preludes slice's own vocabulary -- 37 figures, every
source a prelude, filtered to the running figures fit to tile a prelude
(`extract_cell_vocab.is_prelude_suitable`), built by `tools/corpus/build_prelude_cells.py --slice
preludes` (prelude break plan A1, 2026-09-16). It was mined CORPUS-WIDE from 2026-08-19 (the ~20
motion-prelude movements alone gave only 4 cells, so two seeds routinely drew the SAME figure), until
five auditioned seeds drew a pedal exercise, a gigue, a fantasia, a trio sonata and a concerto; that
pool survives as `corpus_wide_cells.yaml`, read by no genre. Other slices (`preludes`) keep the
per-slice phase-12 mine.

The subject-generator cell source (a kopfmotiv figure) was RETIRED with its engine (retirement
Phase 5, operator ruling 2026-08-19): at prelude speed it could emit only uniform [1/16]*n runs --
ONE rhythm identity for every seed, "every prelude sounds the same, despite rng" -- and its
head-engine successor could not reach the density a prelude needs. The mined pool is the only
figure source with density AND rhythm variety AND provenance tiling; `prelude` and `prelude_arch`
both draw from it. (Both device-schedule genres are figure genres now; the invention is a separate
IMITATIVE Form that draws its subject from the DCP source, not from `draw_cell`.)

Kept at DRAW time: the SEATABILITY gate (the caller's *seats* callable, #0163) and the INTEREST
gate (`no_repeat`; a mined cell is pre-judged by provenance, so the enumeration-tuned tonic-cap
and characteristic-leap heuristics are NOT applied). A metre gate keeps out a cell whose statement
does not divide the composing bar; tiling would truncate its identity every bar. The draw ORDER is
variety-first (`_variety_first`): an interesting cell (a leap or a rhythm change) before the bland
scalar run, shuffled within so successive seeds draw different interesting cells.
"""
from __future__ import annotations

import random
from fractions import Fraction
from pathlib import Path
from typing import Callable

import yaml

from common.constants import PIECE_VALID_METRE_DENOMINATORS
from common.domain import GestureCell, ResolvedBrief
from composition_model.device_schedule_cell_metre import SourcedCell, cell_fits_metre
from composition_model.device_schedule_currency import currency_first
from composition_model.device_schedule_geometry import GRAMMARS_DIR

# The one legal `cell_source`: the slice's own MINED cell vocabulary. The subject-generator
# source was retired with its kopfmotiv engine (retirement Phase 5) -- both device-schedule
# genres (`prelude`, `prelude_arch`) draw mined figures; anything else is a genre-YAML typo,
# and a typo that silently fell through to a default would be the identity defect all over again.
CELL_SOURCE_MINED: str = "mined"

# `cell_kind` marks a device_schedule cell as a tiled FIGURE. The device_schedule seat reads it
# (`device_schedule_seat`); it no longer selects a generator contract (that path is retired).
CELL_KIND_FIGURE: str = "figure"

# One parsed vocabulary per file per process (the same shape as the recipes cache).
_VOCAB_CACHE: dict[Path, tuple[SourcedCell, ...]] = {}
# A salient LEAP at the draw: an interval a FIFTH or wider (>= 4 diatonic steps). Narrower
# skips -- thirds and fourths -- read as broken-chord figuration, not a leap: the operator heard
# the WTC 847 cell (which skips thirds and a fourth) as "running scalar 16ths without leaps",
# against 846/850 whose sixths read AS leaps. A cell earns its place in the shuffled draw by
# carrying such a leap OR a rhythm change; a cell with NEITHER is "bland by construction"
# (operator ruling 2026-08-19) and sorts last. This replaces the density floor as the draw's
# ranking key -- density-first always preferred the one densest cell, which was the uniform
# scalar run, and lost the leap + rhythm variety the ear wants (superseding planner_authority.md
# S11.11's density-first preference; the metre/interest/seat gates below are unchanged).
_FIGURE_LEAP_STEPS: int = 4


def _source_metre(*, path: Path, raw: dict) -> tuple[int, int]:
    """The metre a pool row was MINED in, parsed and validated. Load-bearing since #0507 -- the
    metre gate reads it -- so a row without one is a corrupt pool and not a default (the palette
    asserted its presence long before anything consumed it)."""
    src = raw.get("source")
    assert isinstance(src, dict) and "metre" in src, (
        f"{path}: cell {raw.get('intervals')} carries no source.metre. Every row must record the "
        f"metre its figure was written in -- the metre gate (#0507) and the metre palette both "
        f"read it; re-mine the slice.")
    num, den = (int(x) for x in str(src["metre"]).split("/"))
    assert den in PIECE_VALID_METRE_DENOMINATORS, (
        f"{path}: cell {src} attests metre {num}/{den}, whose denominator is not one a piece can "
        f"carry ({sorted(PIECE_VALID_METRE_DENOMINATORS)}); the source metre is corrupt or the "
        f"mine emitted a metre no engraver can set")
    return num, den


def _load_vocab(path: Path) -> tuple[SourcedCell, ...]:
    """The pool as ROWS -- each cell beside the metre it was mined in (#0507). It used to load the
    cells alone and drop `source.metre`, which is how a 3/8 figure came to tile a 3/4 bar twice."""
    if path in _VOCAB_CACHE:
        return _VOCAB_CACHE[path]
    assert path.exists(), (
        f"no cell vocabulary at {path}. For motion_preludes, rebuild it with "
        f"tools/corpus/build_prelude_cells.py --slice preludes (promotes the staged slice's "
        f"cell_vocabulary.yaml); other slices come from the phase-12 mine (tools/analyse.cmd emits "
        f"data/mined/<slice>/cell_vocabulary.yaml) promoted here.")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and isinstance(data.get("cells"), list) and data["cells"], (
        f"{path} must be a mapping with a non-empty `cells:` list; got "
        f"{type(data).__name__}")
    rows: list[SourcedCell] = []
    for raw in data["cells"]:
        intervals = tuple(int(i) for i in raw["intervals"])
        durations = tuple(Fraction(str(d)) for d in raw["durations"])
        assert len(durations) == len(intervals) + 1, (
            f"{path}: cell {raw.get('source')} has {len(intervals)} intervals against "
            f"{len(durations)} durations; a cell carries one duration per note")
        rows.append((_source_metre(path=path, raw=raw),
                     GestureCell(intervals=intervals, durations=durations)))
    got = tuple(rows)
    _VOCAB_CACHE[path] = got
    return got


def is_bland(cell: GestureCell) -> bool:
    """The operator's 'bland by construction': a running figure with NO salient leap (nothing a
    fifth or wider, `_FIGURE_LEAP_STEPS`) AND no rhythm variation (one duration throughout). A
    leap or a rhythm change is what lifts a cell above the flat scalar run; a cell with neither is
    demoted at the draw so a seed reaches for it only when every interesting cell fails a gate.

    PUBLIC since #0508: the head's pool draw is not the only draw that owes the operator's ruling
    an answer. The COMPANION's derivation draw was a uniform `rng.choice` over the admissible
    derivations with no notion of blandness at all, and that asymmetry never showed only because
    the companion used to be a near-copy of a head that had already passed this ranking. One rule,
    both draws (L002)."""
    has_leap: bool = any(abs(i) >= _FIGURE_LEAP_STEPS for i in cell.intervals)
    has_rhythm_variety: bool = len(set(cell.durations)) > 1
    return not (has_leap or has_rhythm_variety)


def _variety_first(pool: list[SourcedCell]) -> list[SourcedCell]:
    """*pool* reordered so the INTERESTING cells (a leap or a rhythm change) come first and the
    bland ones last -- a preference, never a filter (operator ruling 2026-08-19, superseding the
    density-first ranking planner_authority.md S11.11).

    A STABLE sort over the already-shuffled pool: the seeded shuffle still decides the order
    WITHIN the interesting tier -- so successive seeds draw DIFFERENT interesting cells, the
    cross-seed variety density-first lost by always preferring the one densest cell (the uniform
    scalar run) -- and within the bland tier. Every cell stays present and reachable, so none of
    the three gates below can be emptied by this: it is a sort, not a fourth gate."""
    return sorted(pool, key=lambda row: is_bland(row[1]))


def _interesting(cell: GestureCell) -> bool:
    """kopfmotiv's `no_repeat`, kept at the draw: no consecutive repeated pitch."""
    return all(step != 0 for step in cell.intervals)


# CONTOUR ranking (vm_migration.md S5.6). A caller that wants a SHAPE -- an arpeggio (leaps) or a
# scale (steps) -- ranks the pool by how strongly each cell matches it, instead of by density. The
# `prelude_arch` Form uses this: it is the WTC 846 broken-chord arch, so it asks for `"arpeggio"`
# and the draw returns 846's own figure rather than the densest cell (which the density floor,
# calibrated on the two-voice p10, wrongly prefers over a calm one-voice broken chord). It is NOT
# wired to `brief.idiom` -- that axis was retired from device_schedule (#0306) -- but passed
# explicitly by the model that wants it, so the shipped `prelude` genre's density draw is unchanged.
_CONTOUR_ARPEGGIO: str = "arpeggio"
_CONTOUR_SCALAR: str = "scalar"


def _contour_score(cell: GestureCell, target: str) -> float:
    """The fraction of *cell*'s intervals matching *target*: leaps (>= a third) for an arpeggio,
    steps (a second) for a scale. Ranks the draw; never a filter."""
    n = len(cell.intervals)
    if n == 0:
        return 0.0
    if target == _CONTOUR_ARPEGGIO:
        return sum(1 for i in cell.intervals if abs(i) >= 2) / n
    return sum(1 for i in cell.intervals if abs(i) == 1) / n     # scalar


def _contour_first(pool: list[SourcedCell], target: str) -> list[SourcedCell]:
    """*pool* reordered so cells whose contour matches *target* sort first -- a preference over
    the seeded shuffle, STABLE (shuffle order kept within an equal score), so the draw stays
    deterministic (A005)."""
    return sorted(pool, key=lambda row: -_contour_score(row[1], target))


def draw_cell(
    *, brief: ResolvedBrief, rng: random.Random,
    seats: "Callable[[GestureCell], bool] | None" = None,
    prefer_contour: "str | None" = None,
    prefer_currency: "str | None" = None,
    prefer: "Callable[[GestureCell], bool] | None" = None,
) -> GestureCell:
    """The piece's invariant cell, from the source its GENRE declares.

    `prefer` ranks the cells it admits FIRST -- the MOST significant key, above currency: the seat
    passes the piece's drawn figure SHAPE (device_schedule_shape, operator 2026-09-16: "all cut
    from the same cloth, alternating notes"), so the draw takes a cell of the shape the piece drew
    at the pool's shares rather than whichever shape the ranking happened to put first. A
    preference, never a filter. None keeps the ordering byte-identical.

    `prefer_contour` ("arpeggio"/"scalar") ranks the draw by shape instead of by variety -- the
    Form that wants a shape passes it (prelude_arch asks for "arpeggio"). None keeps the
    variety-first ranking (interesting cells before bland, shuffled within), so the shipped
    device_schedule genres draw a different interesting cell per seed.

    `prefer_currency` ("8th"/"16th"/"32nd") ranks cells of that governing currency first (finding
    0330 Stage 2) -- the MOST significant key, above contour/variety -- so the piece draws a cell in
    its per-seed rhythmic world. A preference, never a filter: with no seatable cell at that currency
    the draw falls back through the rest. None keeps today's behaviour.

    An unknown `cell_source` throws naming the legal value: falling through to a default is how one
    path silently kept a stale source through a rescope."""
    assert brief.cell_source == CELL_SOURCE_MINED, (
        f"genre {brief.genre!r}: cell_source={brief.cell_source!r} is not "
        f"{CELL_SOURCE_MINED!r} (the slice's mined cell vocabulary) -- the subject-generator "
        f"cell source was retired with the kopfmotiv engine. Fix the genre YAML.")
    return _draw_mined_cell(brief=brief, rng=rng, seats=seats, prefer_contour=prefer_contour,
                            prefer_currency=prefer_currency, prefer=prefer)


def _draw_mined_cell(
    *, brief: ResolvedBrief, rng: random.Random,
    seats: "Callable[[GestureCell], bool] | None",
    prefer_contour: "str | None" = None,
    prefer_currency: "str | None" = None,
    prefer: "Callable[[GestureCell], bool] | None" = None,
) -> GestureCell:
    """The seed's figure cell: a seeded shuffle of the slice vocabulary, first candidate
    past the metre + interest (+ *seats*, when given) gates. The same rng stream drawn
    twice gives the same order, so the seat pass returns the probe's cell whenever the
    probe already seats. Never a silent fallback: an empty draw names each gate's toll
    so the fix (widen the vocabulary, the compass, or the metre) is obvious.

    The metre gate is `device_schedule_cell_metre.cell_fits_metre` and it reads the row's SOURCE
    metre (#0507, operator ruling 2026-09-21: a repeat must fit the beats). It used to ask only
    that the statement divide the bar, which let a 3/8 figure tile a 3/4 bar twice and regroup it
    6+6."""
    path = GRAMMARS_DIR / f"{brief.schedule_type}_cells.yaml"
    pool = list(_load_vocab(path))
    rng.shuffle(pool)
    # RANK the shuffled pool: by CONTOUR when the caller asks for a shape (prelude_arch wants an
    # arpeggio), else VARIETY FIRST -- interesting cells (a leap or a rhythm change) before the
    # bland scalar run, shuffled within so successive seeds draw different interesting cells
    # (operator ruling 2026-08-19, superseding the density-first default). A preference, never a
    # filter.
    pool = _contour_first(pool, prefer_contour) if prefer_contour is not None else _variety_first(pool)
    # Currency is the MOST significant preference (finding 0330): sort it LAST so stable-sort layering
    # puts the target-currency cells first while keeping the contour/variety order within each.
    if prefer_currency is not None:
        pool = currency_first(pool, prefer_currency)
    # The caller's own most-significant key (the drawn SHAPE), sorted last so it outranks currency.
    if prefer is not None:
        pool = sorted(pool, key=lambda row: not prefer(row[1]))
    unfit = dull = unseated = 0
    for source_metre, cell in pool:
        if not cell_fits_metre(source_metre=source_metre, cell=cell, metre=brief.metre):
            unfit += 1
            continue
        if not _interesting(cell):
            dull += 1
            continue
        if seats is not None and not seats(cell):
            unseated += 1
            continue
        return cell
    assert False, (
        f"no drawable cell among {len(pool)} in {path.name} (brief seed {brief.seed}, "
        f"metre {brief.metre[0]}/{brief.metre[1]}): {unfit} fail the metre gate (the statement "
        f"must divide the bar AND its repeat must fit the beats, #0507), "
        f"{dull} fail no_repeat, {unseated} are refused by the caller's seat gate (the device "
        f"walk's spun seat on this scoring's figure compass; for a COMPANION draw also 'distinct "
        f"from the head, at the piece's currency'; in a moving-peer dialogue piece -- the arch's "
        f"only gate -- 'a currency no operator ruling refuses in this metre', never 8ths in 3/8, "
        f"planner.peer_rhythm_source.serves_figure). Widen the vocabulary (re-mine the slice), the "
        f"figure voice's "
        f"compass, or compose in a metre the slice actually uses.")
