# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walking bass AGAINST THE FIXED UPPER PARTS (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3, its
build record S8.13.10, his rulings S8.13.17):

- **HARD -- consonance on the beat** (``treated_ok``): a bass note on a beat is consonant with every upper CHORD tone
  sounding over it. An upper NON-chord tone carries its own dissonance against the bass, as in Bach (S8.13.10) -- its
  treatment is the run's harmony term, R7, a cost since S8.13.18 (a tightening everywhere was measured and refused,
  S8.13.18) -- EXCEPT in the episode's LAST bar, the landing (S8.13.19, Bob's BLOCKER at sinfonia C 2 bar 36): there
  an upper non-chord tone not left by step, or LEAPT INTO and left UPWARD by step, is UNTREATED and judged as a chord
  tone. Passing tones, both neighbours, the appoggiatura resolving down and the prepared suspension keep the
  exemption. The interval is read from the LOWER of the two notes: crossing is a cost now, and a crossed fourth is a
  fourth above the true bass.
- **HARD -- passing treatment**: off the beat a bass CHORD tone dissonant with an upper chord tone is arpeggiation and
  free (S8.13.10); a bass NON-chord tone so dissonant is a passing tone, entered and left by step.
- **COST -- Bob's doubled leading tone** (``doubled_leading``, S8.13.15 (c)): a walk note on a raised pitch class an
  upper part sounds at its onset.
- Staying BELOW the uppers and the parallels with them are the checker's costs (voice_crossing, voice_unison,
  parallel_perfect ...): read once, by the checker (L017). ``crossings`` only ESTIMATES them, for the search's order.
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import Note
from weave.weave_walk_frame import Frame

_CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})     # above the lower note, mod 12 (a fourth is not)
_STEP_MAX: int = 2              # semitones: a step


def sounding(notes: Sequence[Note], voice: int, t: Fraction) -> Note | None:
    return next((n for n in notes if n.voice == voice and n.onset <= t < n.onset + n.duration), None)


def lowest_upper(uppers: Sequence[Note], t: Fraction) -> int | None:
    pitches: list[int] = [n.pitch for n in uppers if n.onset <= t < n.onset + n.duration]
    return min(pitches) if pitches else None


def _untreated(fr: Frame, uppers: Sequence[Note], u: Note) -> bool:
    """Upper note *u* is a LANDING tone whose figure does not treat it (module docstring, S8.13.19): not left by step,
    or leapt into and left upward by step."""
    if fr.bar_index(u.onset) != fr.ep.bars - 1:
        return False
    own: list[Note] = [m for m in uppers if m.voice == u.voice]
    prev: Note | None = max((m for m in own if m.onset < u.onset), key=lambda m: m.onset, default=None)
    nxt: Note | None = min((m for m in own if m.onset > u.onset), key=lambda m: m.onset, default=None)
    if nxt is None or not 0 < abs(nxt.pitch - u.pitch) <= _STEP_MAX:
        return True
    return prev is not None and abs(u.pitch - prev.pitch) > _STEP_MAX and nxt.pitch > u.pitch


def _treated(fr: Frame, bass: Sequence[Note], i: int, uppers: Sequence[Note]) -> bool:
    """Bass note *i* is consonant with, or lawfully dissonant against, every upper part (module docstring)."""
    n: Note = bass[i]
    chord: frozenset[int] = fr.slot(n.onset).chord_pcs
    for v in fr.run_parts:
        u: Note | None = sounding(uppers, v, n.onset)
        if u is None or abs(u.pitch - n.pitch) % 12 in _CONSONANT:  # lawcheck: L028 an interval
            continue
        if u.pitch % 12 not in chord and not _untreated(fr, uppers, u):  # lawcheck: L028 a pitch class
            continue
        if n.onset % fr.beat == 0:
            return False
        if n.pitch % 12 in chord:  # lawcheck: L028 an off-beat bass CHORD tone: arpeggiation, free
            continue
        prev, nxt = (bass[i - 1] if i else None), (bass[i + 1] if i + 1 < len(bass) else None)
        if prev is None or nxt is None or abs(n.pitch - prev.pitch) > _STEP_MAX or abs(nxt.pitch - n.pitch) > _STEP_MAX:
            return False
    return True


def treated_ok(fr: Frame, bass: Sequence[Note], uppers: Sequence[Note]) -> bool:
    """Every note of *bass* treated against the fixed *uppers* (module docstring): the HARD law."""
    return all(_treated(fr, bass, i, uppers) for i in range(len(bass)))


def treated_before(fr: Frame, bass: Sequence[Note], uppers: Sequence[Note], stop: int) -> bool:
    """The notes of *bass* before index *stop* treated, each read with its neighbours in *bass* (``treated_ok``'s
    own reading, S8.13.20 C5b: a walk's history before its first seat)."""
    return all(_treated(fr, bass, i, uppers) for i in range(stop))


def crossings(bass: Sequence[Note], uppers: Sequence[Note]) -> int:
    """The bass notes at or above the lowest upper note sounding at their onset (an ESTIMATE of the checker's cost)."""
    return sum(1 for n in bass if (low := lowest_upper(uppers, n.onset)) is not None and n.pitch >= low)


def doubled_leading(fr: Frame, bass: Sequence[Note], uppers: Sequence[Note]) -> int:
    """Bob's doubled leading tone (module docstring): its count over *bass*."""
    out: int = 0
    for n in bass:
        raised: set[int] = {(pc + 1) % 12 for pc in fr.slot(n.onset).raised_natural_pcs}  # lawcheck: L028 the raised pitch classes
        if n.pitch % 12 in raised and any(u.pitch % 12 == n.pitch % 12 for u in uppers  # lawcheck: L028 a pitch class
                                          if u.onset <= n.onset < u.onset + u.duration):
            out += 1
    return out
