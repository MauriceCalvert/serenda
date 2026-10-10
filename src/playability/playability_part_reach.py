"""PER-PART REACH: every attack one keyboard hand strikes alone, held to that hand (G3d,
`docs/Tier3_Design/scarlatti_grips/design.md` S5.3).

A body that states a `hand_span` (one player holding more than one part per hand: `keyboard_3`, `keyboard_4_hands`) is
judged as a whole by `playability_hand_reach`. A keyboard body that states none (`keyboard_2`: one part per hand) is
judged here PART BY PART: a part rides ONE hand -- the instrument actuator whose compass is the part's own, the
precedent `composition_model.sectional_chordal.bass_window` reads -- and every co-onset group it strikes (its line note
and the members struck with it: a scarlatti grip, the duetto's Device D double) must be holdable by that hand
(`ActuatorReach.can_hold`: at most `max_simultaneous` keys, within the instrument's `span`, inside the hand's range).
A single key is always holdable here, as in `body_can_hold`: whether a lone note is in compass is the `range` kind's
question, and a line visiting the other hand's keys is keyboard writing (S001). So a chordless part reports nothing.

Read by the checker's `hand_reach` WARNING (`checker.piece_checker_hand_reach`, `parts=`); the grip search holds the
same hand hard. A part riding no single hand -- a hand-free part (the union of both hands, KB3), a consort instrument,
the harp's one `hands` actuator -- has no per-part reach.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.constants import INSTRUMENTS_DIR
from common.domain import Note, Scoring
from common.ticks import Ticks
from playability.playability_reach_model import ActuatorReach
from playability.playability_schema_loader import load_instrument_reach
from theory.voice_line import voice_lines, voice_members

_HAND_METHOD: str = "span"     # a keyboard hand's reach method (playability_reach_model.VALID_REACH_METHODS)
_KEYBOARD_HANDS_MIN: int = 2   # a keyboard declares two or more actuators, its hands (playability_body_reach)


@dataclass(frozen=True)
class PartReach:
    """One part riding one keyboard hand: its voice and that hand's reach."""
    voice: int
    hand: ActuatorReach


def part_reaches(scoring: Scoring) -> tuple[PartReach, ...]:
    """Every part of *scoring*'s formation riding ONE hand of a keyboard body that states no hand_span, with that
    hand's reach (the instrument file's span and max_simultaneous); empty without a formation."""
    formation = scoring.formation
    if formation is None:
        return ()
    spanned: frozenset[str] = frozenset(b.name for b in formation.bodies if b.hand_span is not None)
    out: list[PartReach] = []
    for voice, part in enumerate(formation.parts):
        if part.body in spanned:
            continue
        hand: ActuatorReach | None = _hand_of(scoring=scoring, voice=voice)
        if hand is not None:
            out.append(PartReach(voice=voice, hand=hand))
    return tuple(out)


def _hand_of(*, scoring: Scoring, voice: int) -> ActuatorReach | None:
    """The keyboard hand *voice* rides: the actuator of its instrument whose compass is the part's own; None when the
    instrument is not a keyboard (fewer than two actuators, or one that is not a hand) or the part rides no one hand."""
    assert voice in scoring.assignments, (
        f"part {voice} of formation {scoring.formation.name if scoring.formation else None!r} has no instrument in the "
        f"scoring's assignments {sorted(scoring.assignments)}: a formation's parts and the scoring's voices are one list")
    inst = scoring.assignments[voice]
    actuators: tuple[ActuatorReach, ...] = load_instrument_reach(INSTRUMENTS_DIR / f"{inst.stem}.yaml").actuators
    if len(actuators) < _KEYBOARD_HANDS_MIN or any(a.method != _HAND_METHOD for a in actuators):
        return None
    return next((a for a in actuators if (a.lo, a.hi) == (inst.sounding_low, inst.sounding_high)), None)


def part_reach_faults(*, notes: list[Note], parts: tuple[PartReach, ...]) -> tuple[tuple[Ticks, int, tuple[int, ...]], ...]:
    """(onset, voice, pitches) at every attack where a part's own sounding pitches -- the co-onset group it strikes,
    line note and members -- cannot be held by its hand (empty == playable). Onset order within each part.

    The groups are the line rule's (`theory.voice_line`: each line note and its `voice_members`), the one grouping the
    checker's sonority kinds read, so a lost marker or an unequal-duration overlap is refused here as there."""
    lines: dict[int, list[Note]] = voice_lines(notes=notes)
    members: dict[int, dict[int, tuple[Note, ...]]] = voice_members(notes=notes)
    hits: list[tuple[Ticks, int, tuple[int, ...]]] = []
    for part in parts:
        for line_note in lines.get(part.voice, []):
            group: tuple[Note, ...] = members[part.voice].get(line_note.onset.ticks, ())
            pitches: tuple[int, ...] = tuple(sorted((line_note.pitch,) + tuple(m.pitch for m in group)))
            if group and not part.hand.can_hold(pitches):
                hits.append((line_note.onset, part.voice, pitches))
    return tuple(hits)
