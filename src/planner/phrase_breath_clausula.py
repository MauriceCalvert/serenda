"""The approach BUILT TOWARD its landing (stage BR, the BR design's S4.2 rule 5): the CLAUSULA, the approach's last
note, a step from the landing tone, and the no-repeat rule into it.

- `land_upper`: the UPPER part's landing member -- the third or the root, whichever of the planned seat's anchors the
  walk's natural last note already steps to; else the third (its root where the seat keeps no third in compass), and
  the last note becomes its step neighbour on the side the walk arrives from. The member is chosen among the seat's
  anchors by step adjacency, an octave never (L025). A one-note approach takes the clausula too: every upper landing
  is reached by step. At the thinning comma's settle (`settle`) the member is W's THIRD alone, its root only where the
  seat keeps no third (S4.2): a walk stepping to the root is re-aimed at the third.
- `lower_clausula`: the LOWER part lands on its root by any interval but the unison: a last note on the landing pitch
  becomes its step neighbour on the side the walk arrives from.
- `put_last`: the clausula written as the approach's last note, a position of the landing window restated in the
  approach window's coordinates by identity (the two may lie in spans of different keys), then the no-repeat rule.
- `no_repeat` (critique 2 MAJOR 2): a clausula that would repeat the approach's previous note HOLDS that note into
  the landing only while the merged note stays under a felt beat (a note of a felt beat is a held note: revision 2's
  one-beat stop); otherwise the previous note takes the landing's OTHER step neighbour, the encircling figure of his
  exemplar (A4 F#4 -> G4, F#5 D#5 -> E5).
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_breath import BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD
from planner.phrase_breath_seat import Placed, anchor, same_position
from planner.spun_runner_geometry import RunnerWindow


def land_upper(*, rw: RunnerWindow, shift: int, last_midi: int, prev_midi: int | None,
               settle: bool) -> tuple[int, int, int | None]:
    """(the member, its anchor at *rw*'s planned seat, the position of *rw* the approach's last note -- now sounding
    *last_midi* after *prev_midi* -- must take, or None where it already steps to the landing). At a thinning comma's
    *settle* the member is W's THIRD alone, its root only where the seat keeps no third (S4.2)."""
    third, root = anchor(rw, shift, BREATH_MEMBER_THIRD), anchor(rw, shift, BREATH_MEMBER_ROOT)
    last = same_position(rw, last_midi)
    members = ((BREATH_MEMBER_THIRD, third), (BREATH_MEMBER_ROOT, root))
    for member, land in members[:1] if settle and third is not None else members:
        if land is not None and last is not None and abs(last - land) == 1:
            return member, land, None
    member, land = (BREATH_MEMBER_THIRD, third) if third is not None else (BREATH_MEMBER_ROOT, root)
    assert land is not None, (
        f"bar {rw.bar}: the planned seat keeps neither a third nor a root in compass, so the upper part has no landing "
        f"tone -- the phrase end cannot breathe at this seat (BR S4.2)")
    to = rw.frame.pos_midi(land)
    side = 1 if last_midi > to else -1 if last_midi < to else 1 if prev_midi is not None and prev_midi > to else -1
    return member, land, land + side


def lower_clausula(walk: list[Placed], *, rw_from: RunnerWindow, rw_to: RunnerWindow, land: int,
                   felt: Fraction) -> list[Placed]:
    """*walk* (in *rw_from*'s coordinates) with a last note on the lower landing *land* (in *rw_to*'s) moved to its
    step neighbour on the side the walk arrives from."""
    to = rw_to.frame.pos_midi(land)
    if rw_from.frame.pos_midi(walk[-1][2]) != to:
        return walk
    prev = rw_from.frame.pos_midi(walk[-2][2]) if len(walk) > 1 else None
    return put_last(walk, rw_from=rw_from, rw_to=rw_to, pos=land + (1 if prev is not None and prev > to else -1),
                    landing=land, felt=felt)


def put_last(walk: list[Placed], *, rw_from: RunnerWindow, rw_to: RunnerWindow, pos: int, landing: int | None,
             felt: Fraction) -> list[Placed]:
    """*walk*'s last note set to *rw_to*'s position *pos*, restated in *rw_from*'s coordinates; then the no-repeat rule
    into *landing* (None: a comma's leading tone, whose approach `phrase_breath_comma` builds)."""
    midi = rw_to.frame.pos_midi(pos)
    here = same_position(rw_from, midi)
    assert here is not None, (
        f"bar {rw_from.bar}: the clausula {midi} is off the approach window's key, so the approach cannot step into "
        f"its landing -- the phrase end is unsuitable for a breath across these two keys (BR S4.2)")
    walk = walk[:-1] + [(walk[-1][0], walk[-1][1], here)]
    return walk if landing is None else no_repeat(walk, rw_from=rw_from, rw_to=rw_to, pos=pos, landing=landing,
                                                  felt=felt)


def no_repeat(walk: list[Placed], *, rw_from: RunnerWindow, rw_to: RunnerWindow, pos: int, landing: int,
              felt: Fraction) -> list[Placed]:
    """*walk* whose clausula (at *rw_to*'s *pos*, a step from *landing*) does not repeat its previous note: the two
    merged while under a felt beat, else the previous note on the landing's other step neighbour."""
    if len(walk) < 2 or walk[-2][2] != walk[-1][2]:
        return walk
    if walk[-2][1] + walk[-1][1] < felt:
        return walk[:-2] + [(walk[-2][0], walk[-2][1] + walk[-1][1], walk[-2][2])]
    midi = rw_to.frame.pos_midi(2 * landing - pos)
    other = same_position(rw_from, midi)
    assert other is not None, (
        f"bar {rw_from.bar}: the encircling note {midi} is off the approach window's key, so the clausula would repeat "
        f"its previous note as a held note of a felt beat -- the phrase end is unsuitable here (BR S4.2)")
    return walk[:-2] + [(walk[-2][0], walk[-2][1], other), walk[-1]]
