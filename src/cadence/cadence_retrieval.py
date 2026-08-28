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

STAMPABILITY (separate from appropriateness). render_retrieved stamps the gesture
verbatim, and output.score_source._validate asserts every onset and duration on the
1/32 legal note-carry grid (D008/L006, never quantised downstream). A final carrying a
sub-grid ornament note -- a written-out trill or a finer run, a 4.6% minority of the
vocabulary -- is a real, appropriate Bach final but not COMPOSABLE here: its ornament
detail is a sign / humanisation-layer value, not composed notes (constants_duration).
So the seeded draw walks from its index to the first STAMPABLE survivor, passing over
the unstampable ones. This is a representation constraint, not a musical filter, and
kept OUT of `_appropriate` deliberately: it leaves the seed->final map stable, so a
piece that already drew a stampable final is unchanged and only a would-be off-grid
draw is redirected (the Am seed-1004 crash: movement 1643's 1/64 leading-tone trill).

LANDING (also draw-time, alongside STAMPABILITY). The vocabulary carries a minority of
finals that do not ARRIVE: the resolving tonic octave is held no longer than the running
surface, so the figuration runs straight through the barline and the close halts rather
than lands (Bob: 'no held/broadened tonic'; BWV 988/592 ends on a single sixteenth). A
landed final BROADENS -- Bach's own overwhelmingly hold the resolving sonority longer than
the running note (corpus: 80% >= 2x the surface, the mode is a half note). `_lands` rejects
a non-arrival at the draw and the walk redirects to the next landing final. Like
STAMPABILITY it is kept OUT of `_appropriate` deliberately, so the seed->final map stays
stable and only a would-be non-arrival draw is redirected -- a piece that already drew a
landing final is unchanged.

No fallback (L030): the skip chooses a different real, appropriate final, never a
degrade; if NO survivor is stampable and landing (a gap in the vocabulary or the brief),
that is surfaced by a throw -- never a silent quantise or a stamped-clausula fallback.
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
from common.constants_duration import LEGAL_GRID
from common.domain import RetrievedFinal
from theory.metre import bar_length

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


def _composable_on_grid(entry: dict) -> bool:
    """True when every stored onset AND duration of both voices lands on the 1/32
    legal note-carry grid (LEGAL_GRID). render_retrieved stamps the gesture verbatim,
    and output.score_source._validate asserts both onset and duration on that grid
    (D008/L006), so a final with a sub-grid ornament note (a written-out trill or a
    finer run) is not STAMPABLE and is passed over at the draw -- never quantised
    downstream. This is a representation constraint, kept out of `_appropriate`
    (see the module docstring, STAMPABILITY)."""
    return all(
        (_frac(onset) / LEGAL_GRID).denominator == 1
        and (_frac(dur) / LEGAL_GRID).denominator == 1
        for line in ("hi", "lo")
        for onset, dur, _midi in entry[line]
    )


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


# A retrieved final is only a proper TWO-VOICE gesture if its voices stay distinct and singable.
# `_appropriate`'s `distinctness` is an aggregate and misses two local defects the mining left in a
# few finals: a run of simultaneous UNISONS where hi and lo collapse to the same trill (-> a
# parallel_perfect run of unisons -- distinct from the idiomatic tonic OCTAVE close), and an internal
# leap wider than an actuator can play, which becomes a physical_leap once the gesture is floor-seated
# (a low pedal jumping up to that unison trill). Both are rejected at the draw; a fit final is drawn
# instead, or the draw throws (no fallback, L030).
_MAX_GESTURE_INTERNAL_LEAP: int = 24   # semitones -- the default actuator physical ceiling
_MIN_UNISON_RUN_REJECTED: int = 2      # two consecutive simultaneous unisons already read as parallel


def _two_voice_fit(entry: dict) -> bool:
    """False for a degenerate retrieved final: voices that collapse to a unison run, a voice with an
    unplayable internal leap, or an UNWARRANTED interior chromatic. See `_MAX_GESTURE_INTERNAL_LEAP`.

    The chromatic test: a tone non-diatonic to the final's OWN key that does NOT resolve by semitone
    within its voice is figural in the source's harmony but reads as an `unwarranted_chromatic` once
    the gesture is stamped against the piece's simpler cadence grid (#0310-class). A minor final's
    raised 6/7 (melodic minor) is diatonic-in-context and kept."""
    from theory.harmony import MAJOR_SCALE_ST, MINOR_SCALE_ST
    hi: tuple[tuple[Fraction, Fraction, int], ...] = _to_voice(entry["hi"])
    lo: tuple[tuple[Fraction, Fraction, int], ...] = _to_voice(entry["lo"])
    for line in (hi, lo):
        for (_o0, _d0, a), (_o1, _d1, b) in zip(line, line[1:]):
            if abs(b - a) > _MAX_GESTURE_INTERNAL_LEAP:
                return False
    lo_at: dict[Fraction, int] = {onset: m for onset, _d, m in lo}
    run: int = 0
    for onset, _d, m in hi:
        run = run + 1 if lo_at.get(onset) == m else 0
        if run >= _MIN_UNISON_RUN_REJECTED:
            return False
    tonic: int = entry["tonic_pc"]
    diatonic: frozenset[int] = frozenset(
        MAJOR_SCALE_ST if entry["mode"] == "major" else MINOR_SCALE_ST
    )
    # Minor: the raised 6 and 7 (melodic-minor ascending) are idiomatic, not chromatic.
    allowed: frozenset[int] = diatonic | (
        frozenset({9, 11}) if entry["mode"] == "minor" else frozenset()
    )
    for line in (hi, lo):
        for i, (_o, _d, m) in enumerate(line):
            rel: int = (m - tonic) % 12  # lawcheck: L028 midi minus tonic pc, mod 12 = the note's pc relative to the tonic
            if rel in allowed:
                continue
            if i + 1 < len(line) and abs(line[i + 1][2] - m) == 1:
                continue  # figural: resolves by semitone
            return False
    return True


def _lands(entry: dict, *, metre: tuple[int, int], subdivision: Fraction) -> bool:
    """False for a retrieved final that does not ARRIVE -- its resolving tonic octave
    is held no longer than the piece's own running motion, so the surface runs straight
    through the barline and the close halts rather than lands (Bob: 'no held/broadened
    tonic', a non-arrival). A landed final BROADENS: Bach's own finals overwhelmingly
    hold the resolving sonority longer than the running note (corpus: 80% hold >= 2x the
    surface, the mode is a half note), and the minority that merely run through are the
    ones the ear rejects (BWV 988/592: a Goldberg variation whose final G-octave is a
    single sixteenth, the last note of the run).

    The resolving sonority is held to the barline by render_retrieved, so its rendered
    length is `bl*bars - arrival_onset` (both outer voices resolved -> the LATER of the
    two last onsets). It must exceed the piece's running_subdivision: a final held one
    surface note is the figuration continuing, not a cadence.

    A draw-time musical reject kept OUT of `_appropriate` deliberately (like STAMPABILITY
    and `_two_voice_fit`): it leaves the seed->final map stable, so a piece that already
    drew a landing final is unchanged and only a would-be non-arrival draw is redirected
    to the next appropriate, landing final (module docstring, LANDING)."""
    end: Fraction = bar_length(metre=metre) * entry["bars"]
    hi: tuple[tuple[Fraction, Fraction, int], ...] = _to_voice(entry["hi"])
    lo: tuple[tuple[Fraction, Fraction, int], ...] = _to_voice(entry["lo"])
    held: Fraction = end - max(hi[-1][0], lo[-1][0])
    return held > subdivision


def draw_retrieved_final(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int,
) -> RetrievedFinal:
    """The appropriate Bach final for a running piece, seed-picked among the fit.

    *subdivision* is the piece's own surface note value (whole-note units); the
    gesture must move at least as fast. *variant* is the planner's seeded draw,
    taken modulo the survivor count so the same brief always draws the same
    final and different seeds vary it. The draw starts at that seeded index and
    walks to the first STAMPABLE, two-voice-FIT, LANDING survivor (module docstring,
    STAMPABILITY / LANDING), so the seed->final map is stable and only a would-be
    off-grid or non-arrival draw is redirected."""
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
    count: int = len(survivors)
    start: int = variant % count  # lawcheck: L028 plain counts -- an index, not a musical quantity
    chosen: dict | None = next(
        (cand for step in range(count)
         if _composable_on_grid(cand := survivors[(start + step) % count])  # lawcheck: L028 plain survivor-list indices, not a musical quantity
         and _two_voice_fit(cand)
         and _lands(cand, metre=metre, subdivision=subdivision)),
        None,
    )
    assert chosen is not None, (
        f"no STAMPABLE, two-voice-FIT, LANDING Bach final for mode={mode} metre={metre[0]}/{metre[1]}: "
        f"all {count} appropriate finals carry sub-1/32 ornament detail that cannot sit on the "
        f"composition grid, collapse to a unison run / an unplayable internal leap, or run through "
        f"the barline without broadening (non-arrival) -- the vocabulary or the brief needs "
        f"widening (no fallback, L030)"
    )
    return RetrievedFinal(
        bwv=chosen["bwv"],
        source_tonic_pc=chosen["tonic_pc"],
        bars=chosen["bars"],
        hi=_to_voice(chosen["hi"]),
        lo=_to_voice(chosen["lo"]),
    )
