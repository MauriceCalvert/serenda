# Degree convention: 1-based. Duration convention: whole-note units.

"""Draw-time SELECTION: which of the drawn subjects makes the better canon at this preset.

The draw was sound in what it guaranteed and blind in what it selected. `canon_engine` filters a
drawn subject for breathing and admits it, then takes the FIRST that solves -- and nothing anywhere
asked whether a subject makes a GOOD canon at its preset's (delay, interval, inversion). This is
that question, and it is answered from the corpus, never from judgement: the bands live in
`data/mined/_corpus/canon_register.yaml` (`tools/research/mine_canon_register.py`), measured over the
canon movements of canonical.db with the canonic pair DETECTED from the notes.

Two terms, and the asymmetry between them is the measurement's own:

  * **Shape.** A canon subject's median sits AWAY from its opening. Bach's does so in 14 of his
    15 shaped canon subjects (`zero_share` 0.067, |offset| 1 to 7 semitones); the composed draw
    parks 48% of its subjects at median == opening. That degenerate cluster is a subject that
    hovers on its first note instead of going somewhere, and it is the one measured difference
    between Bach's canon subjects and composed ones.

  * **Gap, for DIRECT images only.** Bach's realised inter-voice median gap IS the canonic
    interval, within 2 semitones over eleven canons from the unison to the twelfth. So a direct
    pair whose realised gap misses its own map's interval is a canon at an interval it does not
    name -- the gross failure this guards (a drawn subject seating a "canon at the third" with its
    follower a minor sixth BELOW its leader). For an INVERTED image the term is not evaluated at
    all: `gap = axis - 2 * median(leader)`, so a PITCH sets the register and Bach's eight inverted
    canons scatter across 27 semitones. The mine records `target: none` there, and inventing one
    here would be exactly the number this module exists to stop selecting toward.

SELECTION, not repair: nothing here moves a note, relaxes a gate or changes a seat. It ORDERS the
candidates the existing filters already admitted, and `canon_engine` then solves them in that order
and still returns the first that SOLVES. Every legality guarantee -- the breathing filter,
`canon_admit`, the window gate's `check_piece` hard faults, the derivation invariant -- is untouched
and still decides. Pure and deterministic.
"""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from canon.canon_image import image_midis, real_semitones
from common.constants import MINED_DIR
from common.domain_canon import CanonSpec, TransportMap
from weave.weave_line import WeaveLine

BANDS_PATH: Path = MINED_DIR / "_corpus" / "canon_register.yaml"

# The octave the shape statistic is READ at. `median - opening` is seat-INVARIANT: a seat octave
# adds seven diatonic positions to every note, hence a constant twelve semitones to every pitch,
# which cancels in the difference. So this is a scaffold for reading the line, not a register
# decision -- `tests/canon_select_test.py` asserts the invariance rather than asserting the number.
_PROBE_OCTAVE: int = 5
# The do-nothing map: the shape statistic is a property of the GENERATOR line itself, read before
# any image transforms it, so the line is realised through the same `canon_image` mint every image
# uses (L017) rather than through a second pitch reading of its own.
_IDENTITY: TransportMap = TransportMap(
    delay=Fraction(0), scale=Fraction(1), reverse=False, level=0, inversion=False, axis=1,
    mode="tonal")


@dataclass(frozen=True)
class RegisterBands:
    """The mined bands a selection reads. `shape_abs` is the |median - opening| Bach observes when
    it is not zero; `gap_error` is his realised-gap residue against the canonic interval."""

    shape_abs: tuple[int, int]
    gap_error: tuple[int, int]
    # The interquartile band of Bach's canon leaders' median inter-onset interval (`leader_pace`).
    pace: tuple[Fraction, Fraction]


def _pair(raw: object, *, field: str, source: Path) -> tuple[int, int]:
    """One `[lo, hi]` band off the mined file. External data is faulty until proven otherwise."""
    assert isinstance(raw, (list, tuple)) and len(raw) == 2, (
        f"{source}: {field} must be a two-element band, got {raw!r}")
    lo, hi = raw
    assert isinstance(lo, int) and isinstance(hi, int) and lo <= hi, (
        f"{source}: {field} must be two integers low-to-high, got {raw!r}")
    return int(lo), int(hi)


def load_bands(path: Path = BANDS_PATH) -> RegisterBands:
    """The mined register bands, read live from `data/mined/_corpus/` as the canon rhythm table is
    (A003/D018: a band is DATA the engine draws from, never a constant in code)."""
    assert path.is_file(), (
        f"no mined canon register bands at {path}; regenerate them with "
        f"tools/research/mine_canon_register.py --db corpus/canonical.db (main checkout only)")
    raw: object = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    assert isinstance(raw, dict), f"{path}: mined bands must be a mapping, got {type(raw).__name__}"
    shape: object = (raw.get("subject_median_offset") or {}).get("abs_band")
    gap: object = (raw.get("direct") or {}).get("gap_error")
    assert isinstance(gap, dict), f"{path}: direct.gap_error must be a mapping, got {gap!r}"
    pace: object = (raw.get("leader_pace") or {}).get("band")
    assert isinstance(pace, list) and len(pace) == 2 and all(
        isinstance(v, str) and "/" in v for v in pace), (
        f"{path}: leader_pace.band must be two 'a/b' whole-note values, got {pace!r}; regenerate "
        f"with tools/research/mine_canon_register.py")
    lo, hi = Fraction(pace[0]), Fraction(pace[1])
    assert 0 < lo <= hi, f"{path}: leader_pace.band must run low-to-high, got {pace!r}"
    return RegisterBands(
        shape_abs=_pair(shape, field="subject_median_offset.abs_band", source=path),
        gap_error=_pair([gap.get("min"), gap.get("max")], field="direct.gap_error", source=path),
        pace=(lo, hi))


def shape_offset(*, line: WeaveLine, key: str) -> int:
    """The subject's `median - opening` in semitones -- the corpus `smed`, read off the line the
    generator will state. Seat-invariant, so `_PROBE_OCTAVE` does not reach the music."""
    midis: list[int] = image_midis(line=line, key=key, seat_octave=_PROBE_OCTAVE, m=_IDENTITY)
    return sorted(midis)[len(midis) // 2] - midis[0]


def in_shape_band(*, line: WeaveLine, key: str, bands: RegisterBands) -> bool:
    """Whether the subject's median departs its opening by a corpus amount. A zero offset is the
    degenerate cluster Bach almost never writes; beyond the band the line wanders further than any
    canon subject he wrote."""
    return bands.shape_abs[0] <= abs(shape_offset(line=line, key=key)) <= bands.shape_abs[1]


def in_gap_band(*, line: WeaveLine, key: str, spec: CanonSpec, bands: RegisterBands,
                seats: dict[int, int]) -> bool:
    """Whether every DIRECT image pair's realised median gap lands within the corpus residue of the
    interval its own maps name. True by vacuity when the preset has fewer than two direct images --
    an all-inverted preset is not judged on a target the corpus says does not exist."""
    images = [v for v in spec.voices if v.kind == "image" and not v.map.inversion]
    if len(images) < 2:
        return True
    medians: dict[int, int] = {}
    for v in images:
        midis = image_midis(line=line, key=key, seat_octave=seats[v.voice], m=v.map)
        medians[v.voice] = sorted(midis)[len(midis) // 2]
    for i, a in enumerate(images):
        for b in images[i + 1:]:
            planned: int = real_semitones(a.map.level) - real_semitones(b.map.level)
            error: int = (medians[a.voice] - medians[b.voice]) - planned
            if not bands.gap_error[0] <= error <= bands.gap_error[1]:
                return False
    return True


def in_pace_band(*, line: WeaveLine, bands: RegisterBands) -> bool:
    """Whether the subject's median inter-onset interval is one Bach's canon leaders move at. A
    PHRASED dux is built from its subject's cells (canon_engine.md section 11.14), so the subject's
    pace is the whole canon's; an order statistic of durations, so one unit throughout (L028)."""
    ordered: list[Fraction] = sorted(line.durations)
    return bands.pace[0] <= ordered[len(ordered) // 2] <= bands.pace[1]


def rank_key(*, line: WeaveLine, key: str, spec: CanonSpec, bands: RegisterBands,
             seats: dict[int, int]) -> tuple[int, int, int]:
    """The candidate's sort key, HIGHER first, compared in order: `(shape in band, gap in band,
    pace in band)`.

    Booleans and no weights, because the corpus supplies bands and no exchange rate between them --
    a weighted sum would be an invented number wearing a measurement's clothes. The pace term
    ranks only a PHRASED canon, whose length is built from the subject's cells; an unphrased preset
    reads 0 there for every candidate, so its order is unchanged. Ties keep the draw's own attempt
    order, so a preset whose first solving candidate already satisfies every term composes
    byte-identically."""
    return (int(in_shape_band(line=line, key=key, bands=bands)),
            int(in_gap_band(line=line, key=key, spec=spec, bands=bands, seats=seats)),
            int(spec.phrasing is not None and in_pace_band(line=line, bands=bands)))
