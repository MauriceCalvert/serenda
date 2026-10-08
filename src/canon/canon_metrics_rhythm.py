# Duration convention: whole-note units.

"""The canon's BREATHING measurements (design canon_breathing_solution.md section 2, spec S0.1).

Bob's complaint -- *"fourteen bars without a rest, without a long note"* -- had no band until the
corpus was measured; this module is the instrument that band is read with, so a run says whether a
composed canon holds and rests like Bach's rather than leaving that to memory.

Four statistics per voice or pair, all falsifiable, all read from note rows:

  * `value_shares` -- how much of a voice is a long value, and what its base value is;
  * `rest_time_share` -- how much of a voice's elapsed time is silence;
  * `staggered_attack_share` -- how often only ONE of two voices attacks (Bach 0.75-0.79), which is
    what a held note in one voice against motion in the other produces;
  * `dissonant_dyad_share` -- the sounding dyad at each attack, judged by the piece checker's own
    consonance set (L017: one authority, never a private copy).

An IOI is measured between CONSECUTIVE ONSETS, so a voice of n notes has n-1 of them; the final
note's length is not an inter-onset interval and is not invented here. Pure: the `.note` reader and
the printing live in `tools/canon_measure.py` (A010).
"""

from collections import Counter
from fractions import Fraction

from checker.note_stream_reader import NoteRow
from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES
from common.constants_canon import CANON_REST_MIN

_OCTAVE: int = 12


def ioi_events(rows: tuple[NoteRow, ...]) -> list[tuple[Fraction, Fraction, Fraction]]:
    """`(onset, ioi, gap)` per note but the last: the inter-onset interval to the next attack, and
    the gap between this note's release and that attack (negative where the notes overlap)."""
    assert len(rows) >= 2, (
        f"an inter-onset interval needs two notes; this voice has {len(rows)} -- pass a sounding "
        f"voice, or read its single note's duration directly")
    return [(rows[i].onset, rows[i + 1].onset - rows[i].onset,
             rows[i + 1].onset - (rows[i].onset + rows[i].duration))
            for i in range(len(rows) - 1)]


def value_shares(rows: tuple[NoteRow, ...]) -> tuple[float, float, float, Fraction, Fraction]:
    """`(share >= 1/4, share >= 1/2, share <= 1/16, longest IOI, base IOI)`; base is the modal."""
    iois: list[Fraction] = [ioi for _o, ioi, _g in ioi_events(rows)]
    n: int = len(iois)
    counts: Counter = Counter(iois)
    base: Fraction = max(sorted(counts), key=lambda v: counts[v])
    return (sum(1 for d in iois if d >= Fraction(1, 4)) / n,
            sum(1 for d in iois if d >= Fraction(1, 2)) / n,
            sum(1 for d in iois if d <= Fraction(1, 16)) / n,
            max(iois), base)


def rest_time_share(rows: tuple[NoteRow, ...]) -> float:
    """The share of a voice's elapsed time that is SILENCE: the summed gaps at or above
    `CANON_REST_MIN` (below it the gap is articulation) over the summed inter-onset intervals."""
    events = ioi_events(rows)
    rests: Fraction = sum((g for _o, _i, g in events if g >= CANON_REST_MIN), Fraction(0))
    return float(rests / sum((i for _o, i, _g in events), Fraction(0)))


def staggered_attack_share(a: tuple[NoteRow, ...], b: tuple[NoteRow, ...]) -> float:
    """Over the union of the two voices' attack instants, the share at which exactly ONE attacks."""
    onsets_a: set[Fraction] = {r.onset for r in a}
    onsets_b: set[Fraction] = {r.onset for r in b}
    union: set[Fraction] = onsets_a | onsets_b
    assert union, "staggered_attack_share needs at least one attack; both voices are empty"
    return sum(1 for t in sorted(union) if (t in onsets_a) != (t in onsets_b)) / len(union)


def _sounding_at(rows: tuple[NoteRow, ...], t: Fraction) -> NoteRow | None:
    """The row of a voice sounding at `t` (its onset at or before `t`, its release after)."""
    return next((r for r in rows if r.onset <= t < r.onset + r.duration), None)


def dissonant_dyad_share(a: tuple[NoteRow, ...], b: tuple[NoteRow, ...]) -> float:
    """At every attack instant of either voice at which BOTH sound, the share whose dyad is
    dissonant by the piece checker's own consonance set (L017)."""
    dyads: list[tuple[NoteRow, NoteRow]] = []
    for t in sorted({r.onset for r in a} | {r.onset for r in b}):
        na, nb = _sounding_at(a, t), _sounding_at(b, t)
        dyads += [(na, nb)] if na is not None and nb is not None else []
    if not dyads:
        return 0.0
    return sum(1 for x, y in dyads
               if abs(x.midi - y.midi) % _OCTAVE not in PIECE_CONSONANT_SEMITONE_CLASSES) / len(dyads)
