# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Shared corpus head-source reader + head-shape classifier for gesture-first construction.

Loads the Bach-only head_source tables (data/counterpoint/subject_geometry.yaml, section
`head_source`) ONCE and exposes: the head SHAPES per note-count with their Bach counts
(`head_shape_top`), the DISTINCTIVE opening RHYTHMS per note-count (`opening_rhythm_firstN`,
non-uniform only), EVERY listed regular opening rhythm with its Bach count (uniform ones included,
for the corpus-weighted head draw), and a CLASSIFIER that sorts a pitch-level shape into one of the six corpus
head classes (subject_gesture_first.md section 3). One loader so head selection and the class
quota read the same corpus -- no duplicated parse, no hand-authored head list.

Since 2026-09-29 this is one of TWO named head sources (subject_quality_first.md P2/P3). head_source is
the CANONS' frozen table (counterpoint.gesture_compose, their composer). The library's voice-faithful heads
are counterpoint.subject_heads_library (data/mined/_corpus/subject_heads.yaml): the library composer
(counterpoint.subject_library_compose, P6) draws its heads from them, and their prior orders the library
(subject_dcp_result_rank).
`classify` is the one classifier both read.
"""
import ast
from fractions import Fraction
from functools import lru_cache

import yaml

from common.constants import _ROOT

_GEOM = _ROOT / "data" / "counterpoint" / "subject_geometry.yaml"
_LEAP: int = 3   # a diatonic 4th+ (|delta pitch-level| >= 3) is a leap (design section 2b)
_SKIP: int = 2   # a diatonic third: the broken-chord (arpeggio) step

SCALE, NEIGHBOUR, HAMMER, ARPEGGIO, RESOLVED_LEAP, OCTAVE_FRAME = (
    "scale", "neighbour", "hammer", "arpeggio", "resolved_leap", "octave_frame")
HEAD_CLASSES: tuple[str, ...] = (SCALE, NEIGHBOUR, HAMMER, ARPEGGIO, RESOLVED_LEAP, OCTAVE_FRAME)


def classify(shape: tuple[int, ...]) -> str:
    """The head class of a pitch-level shape, by its interval content (design section 3)."""
    iv = [b - a for a, b in zip(shape, shape[1:])]
    if not iv:
        return SCALE
    span = max(shape) - min(shape)
    for i, x in enumerate(iv):                      # resolved leap: a 4th+ then a step back
        if abs(x) >= _LEAP and i + 1 < len(iv):
            nxt = iv[i + 1]
            if 1 <= abs(nxt) <= 2 and (nxt > 0) != (x > 0):
                return RESOLVED_LEAP
    if any(abs(x) >= _LEAP for x in iv):            # a bare leap chain / wide frame
        return OCTAVE_FRAME if span >= 7 else ARPEGGIO
    if any(x == 0 for x in iv):                     # a repeated note
        return HAMMER
    signs = [(x > 0) - (x < 0) for x in iv]
    reversals = sum(1 for i in range(1, len(signs)) if signs[i] != signs[i - 1])
    if reversals >= 1 and span <= 2:               # oscillation about an axis
        return NEIGHBOUR
    if any(abs(x) == _SKIP for x in iv):            # thirds -> a broken chord
        return ARPEGGIO
    return SCALE


@lru_cache(maxsize=1)
def _head_source() -> dict:
    assert _GEOM.is_file(), f"missing {_GEOM}; run tools/corpus/build_subject_geometry.py"
    src = yaml.safe_load(_GEOM.read_text(encoding="utf-8")).get("head_source")
    assert src, f"{_GEOM} has no head_source section; regenerate it"
    return src


@lru_cache(maxsize=1)
def shapes_by_count() -> dict[int, tuple[tuple[tuple[int, ...], int], ...]]:
    """Per note-count n, the (shape, Bach count) pairs from head_shape_top."""
    top = _head_source()["head_shape_top"]
    out: dict[int, tuple[tuple[tuple[int, ...], int], ...]] = {}
    for k, table in top.items():
        n = int(k.removeprefix("head"))
        out[n] = tuple((tuple(ast.literal_eval(s)), int(d["count"]))
                       for s, d in table["distribution"].items())
    return out


@lru_cache(maxsize=1)
def rhythms_by_count() -> dict[int, tuple[tuple[Fraction, ...], ...]]:
    """Per note-count n, the DISTINCTIVE (non-uniform) opening rhythms from opening_rhythm_firstN,
    dropping the 'irregular' bucket and every all-equal (uniform) rhythm."""
    src = _head_source()["opening_rhythm_firstN"]
    out: dict[int, tuple[tuple[Fraction, ...], ...]] = {}
    for k, table in src.items():
        n = int(k.removeprefix("first"))
        rhy: list[tuple[Fraction, ...]] = []
        for r in table["distribution"]:
            if "irregular" in r:
                continue
            vals = tuple(Fraction(x) for x in r.split("|"))
            if len(set(vals)) > 1:
                rhy.append(vals)
        out[n] = tuple(rhy)
    return out


@lru_cache(maxsize=1)
def weighted_rhythms_by_count() -> dict[int, tuple[tuple[tuple[Fraction, ...], int], ...]]:
    """Per note-count n, EVERY listed regular opening rhythm with its Bach count -- the uniform
    (all-equal) rhythms included, only the 'irregular' bucket dropped. The table lists the head of each
    distribution (423 of the 556 first-3 openings), so a count-weighted draw over it reproduces the
    LISTED shares: uniform rhythms are about half of those, and about 40% of every Bach opening."""
    src = _head_source()["opening_rhythm_firstN"]
    out: dict[int, tuple[tuple[tuple[Fraction, ...], int], ...]] = {}
    for k, table in src.items():
        out[int(k.removeprefix("first"))] = tuple(
            (tuple(Fraction(x) for x in r.split("|")), int(d["count"]))
            for r, d in table["distribution"].items() if "irregular" not in r)
    return out
