# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The PLANNED stretto: the plan's lead part, the plan's certified delay, the follower's whole subject (his R19, R2 and
R3, 2026-10-05; docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S25).

``weave_stretto`` builds the one geometry its table certifies -- the foundation leads, the first part answers, the
parts between them hold, the follower breathing at the bar -- and keeps it for the Example A demonstration. A planned
stretto on a woven plan is built here instead:

- the LEAD is the plan's ``EntrySpec.lead_voice``; the FOLLOWER is the weave's choice, the plan naming none -- every
  other part, the one FARTHEST from the lead in the vertical order first (two subjects as far apart as the texture
  allows), a tie to the lower part (the bass answering carries the harmony) (``stretto_followers``);
- every remaining part SUPPORTS on its own side of the pair (``weave_dwell.support_side``), one held tone in its
  ``dwell_lane`` lane for the lead's span, as the marches already read a support above or below their pair; a support
  BELOW both subjects is the bass (``as_bass``);
- the follower states EVERY note of its line (the subject, or its inversion for a mirror stretto), ending ``delta``
  after the lead -- the bar after it reads the overhang (``weaver_search``'s gap fill, S25).

The subject library certifies the delay as invertible-consonant, so any pair of parts is certified at the line level;
this module builds the surface and the search's gate certifies it.
"""
from fractions import Fraction

from weave.weave_complex import WeaveComplex
from weave.weave_dwell import dwell_lane, dwell_note, support_side
from weave.weave_stretto_hold import stretto_hold
from weave.weave_line import WeaveLine
from weave.weave_note import Placed, surface_sorted
from weave.weave_parts import WeaveParts
from weave.weave_place import realize_line, seat_octave_for


def stretto_followers(parts: WeaveParts, lead: int) -> tuple[int, ...]:
    """The parts that may answer a stretto led by *lead*, in the order they are tried: farthest from the lead in the
    vertical order first, a tie to the lower part."""
    at: int = parts.order.index(lead)
    return tuple(sorted((p for p in parts.order if p != lead),
                        key=lambda p: (-abs(parts.order.index(p) - at), -parts.order.index(p))))


def planned_stretto_notes(
    *, cx: WeaveComplex, delta: Fraction, lead: int, follower: int, level: int, onset: Fraction, prov: str,
    last: dict[int, int], follower_line: WeaveLine | None = None,
) -> list[Placed] | None:
    """The subject in *lead* at *onset* and, *delta* later, WHOLE in *follower* (``follower_line``: the subject, or
    its inversion for a mirror stretto), both at *level*, every other part holding one lawful tone on its own side of
    the pair for the lead's span (module docstring). ``last`` is each part's last sounding pitch before the entry: a
    support's hold is drawn nearest its own line (#0430). None when no lawful hold exists: the delay is not a stretto
    on these parts here."""
    subject: WeaveLine = cx.lines[0]
    answer: WeaveLine = subject if follower_line is None else follower_line
    lead_notes: list[Placed] = realize_line(
        line=subject, key=cx.key, level=level, voice=lead, pace=cx.pace_for(lead, "S"), onset=onset, role="S",
        seat_octave=seat_octave_for(line=subject, key=cx.key, level=level, band=cx.bands[lead], centre=cx.centres[lead]),
        prov=f"{prov}.lead")
    fol_notes: list[Placed] = realize_line(
        line=answer, key=cx.key, level=level, voice=follower, pace=cx.pace_for(follower, "S"), onset=onset + delta,
        role="S", prov=f"{prov}.fol",
        seat_octave=seat_octave_for(line=answer, key=cx.key, level=level, band=cx.bands[follower],
                                    centre=cx.centres[follower]))
    upper, lower = ((lead_notes[0].pitch, fol_notes[0].pitch) if cx.parts.above(lead, follower)
                    else (fol_notes[0].pitch, lead_notes[0].pitch))
    subjects: list[Placed] = lead_notes + fol_notes
    supports: tuple[int, ...] = tuple(p for p in cx.parts.order if p not in (lead, follower))
    sides = tuple(support_side(support=s, weave_voices=(lead, follower), parts=cx.parts) for s in supports)
    lanes = tuple(dwell_lane(band=cx.bands[s], apex=None if cx.apex is None else cx.apex[s], upper=upper, lower=lower,
                             side=side) for s, side in zip(supports, sides))
    assert len(supports) in (1, 2), (
        f"{prov}: a stretto of {len(cx.parts.order)} parts leaves {supports} to support -- a weave has three or four")
    if len(supports) == 1:
        held: Placed | None = dwell_note(
            key=cx.key, metre=cx.metre, surface=subjects, lane=lanes[0], harmony=[upper, lower],
            prev=last.get(supports[0]), onset=onset, duration=subject.total, voice=supports[0], prov=f"{prov}.dwell",
            as_bass=sides[0] == "below", home=cx.home_windows.get(supports[0]))
        return None if held is None else surface_sorted(subjects + [held])
    # The pair holds for the lead's span where it stays consonant through it, else is re-struck each half bar
    # (weave_stretto_hold, toccata_implement.md S4l).
    pair: list[Placed] | None = stretto_hold(
        key=cx.key, metre=cx.metre, subjects=subjects, lanes=(lanes[0], lanes[1]), harmony=[upper, lower],
        prevs=(last.get(supports[0]), last.get(supports[1])), onset=onset, duration=subject.total,
        voices=(supports[0], supports[1]), prov=f"{prov}.dwell", lower_as_bass=sides[1] == "below",
        homes=(cx.home_windows.get(supports[0]), cx.home_windows.get(supports[1])))
    return None if pair is None else surface_sorted(subjects + pair)
