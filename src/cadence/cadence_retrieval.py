"""Draw a real Bach final from the corpus vocabulary (operator ruling 2026-08-21).

The cadence writer no longer stamps a hand-written clausula for a running final;
it draws one of Bach's actual finals (`data/cadences/bach_finals.json`, built by
tools/extract_bach_finals.py), filtered to the ones APPROPRIATE for the piece's
last bars and seed-selected among the survivors -- seed demoted to a tiebreak
over an already-fitting set, never the selector over the whole heavy menu.

Appropriateness, in order (the filters the operator agreed 2026-08-21):
  * mode           -- major vs minor, hard: a minor close on a major piece is wrong;
  * metre          -- the gesture has to fit the bar;
  * surface rhythm -- the gesture's motion must match the piece's, or the close
                      ruptures the running texture (the cadenza_grande failure);
  * rooted+octave  -- both outer voices land on the tonic (the bare octave close);
  * distinctness   -- a genuine two-line clausula, not a monophonic slice;
  * soprano ambit  -- the top voice stays in a soprano range, not a reduction of a
                      thick texture whose HI line plunges onto inner voices.

No fallback (L030): if nothing fits, that is a gap in the vocabulary or the
brief, surfaced by a throw -- never a silent degrade to a stamped clausula.
"""

import json
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from common.constants import (
    CADENCE_BACH_FINALS_PATH,
    CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES,
    CADENCE_RETRIEVAL_MIN_DISTINCTNESS,
    CADENCE_RUNNING_SUBDIVISION_TOLERANCE,
)
from common.domain import RetrievedFinal

# The onset/duration grid the stored floats round to: musical durations are
# multiples of a 192nd of a whole note (covers 32nds and triplet subdivisions),
# so this recovers the exact Fraction from the JSON's rounded decimal.
_DURATION_GRID: int = 192


@lru_cache(maxsize=1)
def _library(path: Path = CADENCE_BACH_FINALS_PATH) -> tuple[dict, ...]:
    """The extracted finals, loaded and cached once (A005: read-only data)."""
    payload = json.loads(path.read_text(encoding="ascii"))
    finals = tuple(payload["finals"])
    assert finals, f"empty final-cadence vocabulary at {path}"
    return finals


def _frac(x: float) -> Fraction:
    """Recover the exact musical Fraction from a stored rounded decimal."""
    return Fraction(x).limit_denominator(_DURATION_GRID)


def _appropriate(
    entry: dict, *, mode: str, metre: tuple[int, int], subdivision: Fraction,
) -> bool:
    """Every appropriateness filter, ANDed. See the module docstring."""
    ceiling: float = float(subdivision) * CADENCE_RUNNING_SUBDIVISION_TOLERANCE
    return (
        entry["mode"] == mode
        and tuple(entry["metre"]) == metre
        and entry["subdivision"] <= ceiling
        # Rooted AND octave-closed: both outer voices land on the tonic, the bare
        # octave/unison that ends a two-voice invention (14/15 of Bach's own).
        and entry["final_pc_lo"] == entry["tonic_pc"]
        and entry["final_pc_hi"] == entry["tonic_pc"]
        and entry["distinctness"] >= CADENCE_RETRIEVAL_MIN_DISTINCTNESS
        and entry["hi_range"] <= CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES
    )


def _to_voice(rows: list) -> tuple[tuple[Fraction, Fraction, int], ...]:
    """A stored [onset, dur, midi] line as exact-Fraction (onset, dur, midi)."""
    return tuple((_frac(o), _frac(d), int(m)) for o, d, m in rows)


def draw_retrieved_final(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int,
) -> RetrievedFinal:
    """The appropriate Bach final for a running piece, seed-picked among the fit.

    *subdivision* is the piece's own surface note value (whole-note units); the
    gesture must move at least as fast. *variant* is the planner's seeded draw,
    taken modulo the survivor count so the same brief always draws the same
    final and different seeds vary it."""
    survivors: list[dict] = sorted(
        (e for e in _library()
         if _appropriate(e, mode=mode, metre=metre, subdivision=subdivision)),
        key=lambda e: e["movement_id"],
    )
    assert survivors, (
        f"no Bach final fits mode={mode} metre={metre[0]}/{metre[1]} "
        f"subdivision<={float(subdivision) * CADENCE_RUNNING_SUBDIVISION_TOLERANCE:.4f} "
        f"(rooted, distinct): the vocabulary or the brief needs widening -- "
        f"no fallback (L030)"
    )
    idx: int = variant % len(survivors)  # lawcheck: L028 plain counts -- an index, not a musical quantity
    chosen: dict = survivors[idx]
    return RetrievedFinal(
        bwv=chosen["bwv"],
        source_tonic_pc=chosen["tonic_pc"],
        bars=chosen["bars"],
        hi=_to_voice(chosen["hi"]),
        lo=_to_voice(chosen["lo"]),
    )
