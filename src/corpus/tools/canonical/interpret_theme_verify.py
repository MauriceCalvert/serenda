"""T5 verify tail: the three SUBJECTIVE tTheme roles (ritornello / episode / countersubject).

Pure + deterministic. The three mechanical roles (`head`, `subject`, `answer`) are read off the
interval string alone and are stated at 0.5..0.9; these three are structural claims ON TOP of
that reading -- where an entry sits, where the subject is absent, what runs against it -- so
each carries a low confidence and belongs to the verify tail (finding 0190).

Every one of them is defined against material this pass ALREADY has: the head span, the
restatement list, the streams, and T4's cadence onsets. None re-reads the notes and none needs a
bar, so the ritornello/countersubject roles survive a movement whose metre the corpus refused --
only the cadence-dependent half (ritornello, and the episode's cadence veto) is withheld there,
because T4 itself is withheld there.

A011 note: `analysis/form/form_windows._return_marker` is the ancestor of `returns`, and is
deliberately NOT imported -- A009 lets `analysis` depend on `corpus` and never the reverse. Its
0.7-similarity window signature is also not what is wanted here: this pass already holds EXACT
interval matches, which is a strictly stronger near-verbatim test than a signature overlap.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.interpret_theme import Match

# A return is PROMPT or it is not a return. A ritornello re-enters AT the seam the cadence cuts;
# an entry eight bars later is simply the next entry, and calling it a return would label every
# post-cadential subject statement in the corpus. Two whole notes is the loosest bound that still
# means "at the seam" across the metres the corpus holds (two bars of 4/4, two and two thirds of
# 3/4) -- an offset bound rather than a bar count, so it holds where the metre was refused.
RETURN_WINDOW = 2.0
RETURN_CONF = 0.5           # the interval match is exact; the STRUCTURAL claim is the weak half
EPISODE_CONF = 0.4          # derived by inversion -- no positive evidence, only absence
COUNTERSUBJECT_CONF = 0.3   # the finding's ceiling: genuinely subjective
# A countersubject must be a FIGURE, not an incident. Three directed intervals (four notes) is the
# shortest run that can fail to match by accident; below it, any two lines agree too often.
_CS_MIN = 3
_EPS = 1e-9


@dataclass(frozen=True)
class RoleSpan:
    """A labelled span. `actuator` is None exactly for a MOVEMENT_ROLES role."""
    actuator:   int | None
    off_lo:     float
    off_hi:     float
    role:       str
    confidence: float


def returns(entries: list[Match], cadences: list[float]) -> frozenset[int]:
    """Indices into ``entries`` of the restatements that re-enter at a structural seam.

    One per cadence at most, and the EARLIEST qualifying entry -- a ritornello returns once per
    seam, so a stretto pair after one cadence must not label both entries a return.
    """
    out: set[int] = set()
    for onset in cadences:
        prompt = [i for i, m in enumerate(entries) if m.quality == "exact"
                  and onset - _EPS <= m.off_lo <= onset + RETURN_WINDOW]
        if prompt:
            out.add(min(prompt, key=lambda i: (entries[i].off_lo, entries[i].actuator)))
    return frozenset(out)


def episodes(covered: list[tuple[float, float]], cadences: list[float], end: float,
             least: float) -> list[RoleSpan]:
    """The spans no entry occupies and no cadence divides, each at least ``least`` long.

    ``least`` is the HEAD's own length, not a constant: an episode is a stretch where the subject
    could have been stated and was not, so the subject itself is the only non-arbitrary yardstick
    for how long that stretch must be. A cadence strictly inside a gap disqualifies it -- that gap
    is a structural division, which is a different fact from the subject being absent.
    """
    out: list[RoleSpan] = []
    cursor = min(lo for lo, _hi in covered) if covered else end
    for lo, hi in sorted(covered) + [(end, end)]:
        divided = any(cursor + _EPS < c < lo - _EPS for c in cadences)
        if lo - cursor >= least and not divided:
            out.append(RoleSpan(None, cursor, lo, "episode", EPISODE_CONF))
        cursor = max(cursor, hi)
    return out


def countersubject(*, lead: tuple, answer: Match, entries: list[Match],
                   streams: list[tuple]) -> list[RoleSpan]:
    """The lead's material against the answer, IF it recurs against a later entry.

    The recurrence test is the whole label: material merely concurrent with the answer is just
    whatever the lead happened to be playing. Only when the SAME interval figure returns against a
    later entry, in a stream that is not the one carrying that entry, is it a countersubject
    rather than an accident -- and the rows then mark every place it does.
    """
    figure = _figure(lead, answer.off_lo, answer.off_hi)
    if figure is None or len(figure) < _CS_MIN:
        return []
    recur = [(s[0], e.off_lo, e.off_hi)
             for e in entries if e.off_lo > answer.off_lo + _EPS
             for s in streams if s[0] != e.actuator and _figure(s, e.off_lo, e.off_hi) == figure]
    if not recur:
        return []
    return [RoleSpan(lead[0], answer.off_lo, answer.off_hi, "countersubject",
                     COUNTERSUBJECT_CONF)] + [
        RoleSpan(a, lo, hi, "countersubject", COUNTERSUBJECT_CONF) for a, lo, hi in recur]


def _figure(stream: tuple, lo: float, hi: float) -> list[int] | None:
    """One stream's directed intervals wholly inside [lo, hi), or None if it has none to give.

    The LAST note in the window is dropped: its interval points at the note after the window, so
    keeping it would compare a figure against material outside the span being labelled. A None or
    a doubtful interval refuses the whole window, exactly as `interpret_theme` refuses a head.
    """
    _actuator, intervals, offsets, doubts = stream
    inside = [i for i, o in enumerate(offsets) if lo - _EPS <= o < hi - _EPS][:-1]
    if not inside:
        return None
    if any(intervals[i] is None or doubts[i] for i in inside):
        return None
    return [int(intervals[i]) for i in inside]
