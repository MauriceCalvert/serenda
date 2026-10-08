# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A run line PLACED in its part (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.2): the weave's own placement
(``weave_place.realize_line``, the part's pace) at each lap's onset and level; the notes a part would sound before its
own previous material ends are dropped (the lead-in, S8.13.1: each part begins where its own material ends). SEATS:
the part's two seat octaves whose first note lies nearest its last pitch, the whole placed line inside its COMPASS (the
planned band only a rank, critique B1). ``heard``: the block as the plan sounds it (``weave_alteration.sounded``).
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import Note
from weave.weave_alteration import sounded
from weave.weave_line import WeaveLine
from weave.weave_note import Placed, to_notes
from weave.weave_place import realize_line
from weave.weave_walk_frame import Frame

SEATS_PER_PART: int = 2
_SEAT_OCTAVES: int = 11         # every octave a MIDI compass can seat a line's reference in


def place(fr: Frame, line: WeaveLine, part: int, seat: int, onsets: Sequence[tuple[Fraction, int]],
          tag: str, lap2: WeaveLine | None = None) -> list[Placed]:
    """*line* in *part* at seat octave *seat*, once per (onset, level) of *onsets*, from the part's own end; the
    second lap sounds *lap2* where given (a varied lap, ``weave_ep_authored``)."""
    out: list[Placed] = []
    for i, (t, level) in enumerate(onsets):
        ln: WeaveLine = lap2 if i == 1 and lap2 is not None else line
        out += [p for p in realize_line(line=ln, key=fr.cx.key, seat_octave=seat, level=level, voice=part, onset=t,
                                        role=ln.name, prov=f"{tag}.c{i}", pace=fr.cx.pace_for(part, ln.name))
                if p.onset >= fr.free_at[part]]
    return out


def seated(fr: Frame, line: WeaveLine, part: int, onsets: Sequence[tuple[Fraction, int]], prev: int,
           tag: str) -> list[list[Placed]]:
    """The placements of *line* at the part's ``SEATS_PER_PART`` seat octaves nearest *prev*, inside its compass."""
    lo, hi = fr.cx.compass[part]
    fits: list[tuple[int, int, list[Placed]]] = []
    for s in range(_SEAT_OCTAVES):
        notes: list[Placed] = place(fr, line, part, s, onsets, tag)
        if notes and all(lo <= n.pitch <= hi for n in notes):
            fits.append((abs(notes[0].pitch - prev), s, notes))
    return [n for _d, _s, n in sorted(fits, key=lambda f: (f[0], f[1]))[:SEATS_PER_PART]]


def heard(fr: Frame, placed: list[Placed]) -> list[Note]:
    """*placed* as the plan sounds it, as notes."""
    return to_notes(sounded(block=placed, grid=fr.plan.harmonic_grid), fr.cx.key)
