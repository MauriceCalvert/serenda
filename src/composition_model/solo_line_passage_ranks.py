"""The RE-FITS of a passage's free ranks (`docs/Tier3_Design/violin_prelude.md` S11.4): how a held figure's ranks
move when the chord changes under it. Nothing is drawn; a bar nothing fits refuses (L030, L021).

A chord is the set of pitch classes the bar SOUNDS -- the grid slot's `chord_pcs` on the compose path, which
carries a minor key's raised leading tone and an applied dominant's raised third -- so every pitch here is a
sounding pitch, and the plan's admits and these re-fits read the same definitions
(`solo_line_frame_walk.other_pitches`, `voicings`; A007).

THE OTHER RANK of a pin passage (`HOLD`): O holds while it is admissible; otherwise it takes the admissible pitch
nearest it, ties lower. A passage's first bar takes the admissible pitch nearest the pin.

A FALL (`LEAST_MOTION`): a voicing is (bass, inner, upper, top), the bass and then the chord's members one each,
rising, above it and under the apex. A pinned bass is the passage's own. A FREE bass (the departure's) enters on
the member nearest `entry` whose close voicing fits, ties lower, then holds while it is a member and otherwise
moves to the nearest member, ties lower. A passage's first bar takes the close voicing above its bass; every
later bar the complete voicing that moves least from the bar before -- ties to the most held notes, then the
lower voicing.

Both are pure functions of hashable arguments and memoized, since the surface census asks the same question of
every walk that reaches the same bar in the same state.
"""
from __future__ import annotations

from functools import lru_cache

from common.domain_frame import Passage
from common.note_event import midi_name
from common.domain_model_parts import PITCH_CLASSES
from composition_model.solo_line_frame_walk import other_pitches, voicings

HOLD = "hold"                     # `passages.yaml` refit.other: the one rule `other_rank` implements
LEAST_MOTION = "least_motion"     # `passages.yaml` refit.fall: the one rule `fall_voicing` implements
Voicing = tuple[int, ...]         # (bass, inner, upper, top)


@lru_cache(maxsize=None)
def other_rank(*, members: frozenset[int], passage: Passage, bar: int, floor: int, apex: int,
               before: int | None) -> int:
    """O at `bar` of a pin passage under a chord of `members`, after `before` (None on the passage's first bar)."""
    found = other_pitches(members=members, passage=passage, bar=bar, floor=floor, apex=apex)
    assert found, (
        f"{passage.role} bar {bar}: the chord {sorted(members)} leaves the other rank no pitch beside the pin "
        f"{midi_name(passage.pin)}; the walk admits a root only if its realised triad leaves one, so this chord "
        f"is not the one the walk admitted -- the grid and the plan disagree")
    if before in found:
        return before
    near = passage.pin if before is None else before
    return min(found, key=lambda pitch: (abs(pitch - near), pitch))


@lru_cache(maxsize=None)
def fall_voicing(*, members: frozenset[int], passage: Passage, floor: int, apex: int, entry: int,
                 before: Voicing | None) -> Voicing:
    """A fall bar's voicing under a chord of `members`, after `before` (None on the passage's first bar)."""
    bass = passage.bass if passage.bass is not None else _free_bass(
        members=members, floor=floor, apex=apex, entry=entry, before=None if before is None else before[0])
    found = voicings(members=members, bass=bass, apex=apex)
    assert found, (
        f"{passage.role}: the chord {sorted(members)} has no complete voicing over {midi_name(bass)} under the "
        f"apex {midi_name(apex)}; the walk admits a fall root only if its realised triad has one")
    if before is None:
        return (bass,) + found[0]
    return (bass,) + min(found, key=lambda v: (sum(abs(a - b) for a, b in zip(v, before[1:], strict=True)),
                                               -sum(a == b for a, b in zip(v, before[1:], strict=True)), v))


def _free_bass(*, members: frozenset[int], floor: int, apex: int, entry: int, before: int | None) -> int:
    """A free bass: on entry the member nearest `entry` with a voicing over it, then held while it is a member."""
    pitches = [p for p in range(floor, apex) if p % PITCH_CLASSES in members]  # lawcheck: L028 pitch-class fold
    if before is None:
        entering = [p for p in sorted(pitches, key=lambda p: (abs(p - entry), p))
                    if voicings(members=members, bass=p, apex=apex)]
        assert entering, f"no member of {sorted(members)} between {midi_name(floor)} and the apex carries a voicing"
        return entering[0]
    if before in pitches:
        return before
    return min(pitches, key=lambda p: (abs(p - before), p))
