# Duration convention: whole-note units.

"""How long a four-part stretto's two supports HOLD (docs/Tier3_Design/toccata/toccata_implement.md S4l).

A planned stretto (`weave_stretto_plan`) held both supports for the subject's whole span, drawn consonant with the
two subjects' FIRST notes (`weave_dwell.dwell_pair`). A subject moves under its hold: capriccio C/1002's fugue b19
(work b47) held B-flat4/F4 over the bass's subject D C D E F E D E, and the subject's long E on beat 3 stood a tritone
and a minor ninth against the hold (Bob: "a BLOCKER ... a held B-flat chord sits over a bass subject that settles on E
natural").
No tone is consonant over both the D and the E, so no whole-span hold could fit. The dwell law was mined from Bach's
held inner voices of a dotted crotchet or longer (`weave_dwell`); a half bar is inside it.

So the supports are ranked, never vetoed (a dissonance against a held note is a checker WARNING): the whole-span hold
where the held pair is consonant with the subjects' sounding notes at every half-bar strong beat it spans; else the
pair RE-STRUCK at each half bar, each half drawn against that half's own attacking notes; else the whole-span hold
(the best complete result, its dissonance traced by the checker); None only where no hold is lawful at all.
"""
from __future__ import annotations

from fractions import Fraction

from theory.metre import bar_length
from weave.weave_dwell import Band, Fourths, consonant, dwell_pair
from weave.weave_note import Placed

_FOURTHS: Fourths = "over_bass"


def _sounding(subjects: list[Placed], at: Fraction) -> list[int]:
    return [p.pitch for p in subjects if p.onset <= at < p.off]


def _strong(onset: Fraction, duration: Fraction, metre: tuple[int, int]) -> list[Fraction]:
    """The half-bar onsets inside [onset, onset + duration)."""
    half: Fraction = bar_length(metre=metre) / 2
    return [onset + k * half for k in range(int(duration / half))]


def _holds_through(held: list[Placed], subjects: list[Placed], beats: list[Fraction]) -> bool:
    return all(consonant(h.pitch, sounding, _FOURTHS) for at in beats if (sounding := _sounding(subjects, at))
               for h in held)


def stretto_hold(*, key: str, metre: tuple[int, int], subjects: list[Placed], lanes: tuple[Band, Band],
                 harmony: list[int], prevs: tuple[int | None, int | None], onset: Fraction, duration: Fraction,
                 voices: tuple[int, int], prov: str, lower_as_bass: bool = False,
                 homes: tuple[Band | None, Band | None] = (None, None)) -> list[Placed] | None:
    """The two supports under a four-part stretto (module docstring), upper first, each at its *homes* window first
    (``weave_dwell``)."""
    common: dict = dict(key=key, metre=metre, lanes=lanes, voices=voices, fourths=_FOURTHS,
                        lower_as_bass=lower_as_bass, homes=homes)
    whole: list[Placed] | None = dwell_pair(**common, surface=subjects, harmony=harmony, prevs=prevs, onset=onset,
                                            duration=duration, prov=prov)
    beats: list[Fraction] = _strong(onset, duration, metre)
    if whole is not None and _holds_through(whole, subjects, beats):
        return whole
    halves: list[Placed] = []
    reach: tuple[int | None, int | None] = prevs
    span: Fraction = duration / len(beats) if beats else duration
    for k, at in enumerate(beats):
        sounding: list[int] = _sounding(subjects, at) or harmony
        part: list[Placed] | None = dwell_pair(**common, surface=subjects + halves, harmony=sounding, prevs=reach,
                                               onset=at, duration=span, prov=f"{prov}.h{k}")
        if part is None or len(part) < len(voices):
            return whole
        halves += part
        reach = (part[0].pitch, part[1].pitch)
    return halves if len(beats) > 1 else whole
