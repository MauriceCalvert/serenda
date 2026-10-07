# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's LAWS on the line so far plus a candidate half bar, split by his rulings of 2026-10-07
(docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.17-S8.13.18):

- ``hard_ok`` -- HARD: N4 (a step or a consonant leap within an octave as spelled, nothing repeated) on every join the
  new notes make, and the treatment against the fixed upper parts (``weave_walk_against.treated_ok``: beat
  consonance, passing tones).
- ``own_cost`` -- the walk's own COST: Bob's doubled leading tone (``weave_walk_against.doubled_leading``).
- ``estimate`` -- the checker's costs ESTIMATED, for the search's ORDER only (the checker reads the true cost when a
  candidate is drawn, ``weave_walk_step.checked``): the checker's own at-source pair predicates between the walk and
  each run part (L017: ``find_pair_parallels``, ``find_pair_beat_octaves``, ``find_pair_metric_parallels``) on the
  new notes, and the crossings.
The PREFERENCES (N1, N2, the circle, R6, GS1-GS4) are ``weave_walk_prefs``'. N3 is deleted.
"""
from collections.abc import Sequence

from checker.piece_checker_beat_octaves import find_pair_beat_octaves, find_pair_metric_parallels
from checker.piece_checker_parallels import find_pair_parallels
from common.domain import Note
from weave.weave_walk_against import crossings, doubled_leading, treated_ok
from weave.weave_walk_contour import spelled_ok
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote, as_notes

_METRIC_REACH: int = 8          # the walk notes the pair predicates read back (a bar)
_AGAINST_REACH: int = 6         # the walk notes read against the uppers: the new ones (lead-in included), at least 6


def hard_ok(fr: Frame, bass: Sequence[BassNote], new: Sequence[BassNote], uppers: Sequence[Note]) -> bool:
    """The HARD laws on *new* after *bass* (module docstring); *new* may end on the provisional next seat."""
    line: list[BassNote] = list(bass) + list(new)
    joins: list[BassNote] = line[max(0, len(bass) - 1):]
    if any(a.pitch == b.pitch or not spelled_ok(b.pos - a.pos, abs(b.pitch - a.pitch)) for a, b in zip(joins, joins[1:])):
        return False
    return treated_ok(fr, as_notes(fr, line[-max(_AGAINST_REACH, len(new) + 1):]), uppers)


def own_cost(fr: Frame, new: Sequence[BassNote], uppers: Sequence[Note]) -> int:
    """The walk's own cost on *new* (module docstring)."""
    return doubled_leading(fr, as_notes(fr, new), uppers)


def estimate(fr: Frame, bass: Sequence[BassNote], new: Sequence[BassNote], uppers: Sequence[Note]) -> int:
    """The checker's cost on *new* after *bass*, ESTIMATED by its own pair predicates (module docstring)."""
    if not new:
        return 0
    line: list[Note] = as_notes(fr, (list(bass) + list(new))[-(len(new) + _METRIC_REACH):])
    t_new = new[0].onset
    out: int = crossings(as_notes(fr, new), uppers)
    for v in fr.run_parts:
        upper: list[Note] = [n for n in uppers if n.voice == v and n.onset + n.duration > line[0].onset]
        found = find_pair_parallels(upper, line, v, fr.foundation) + find_pair_beat_octaves(upper, line, metre=fr.cx.metre) \
            + find_pair_metric_parallels(upper, line, metre=fr.cx.metre)
        out += sum(1 for f in found if f.onset >= t_new)
    return out
