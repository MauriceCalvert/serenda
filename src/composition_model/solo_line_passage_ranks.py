"""The RE-FITS of a passage's free ranks (`docs/Tier3_Design/violin_prelude.md` S11.4; `cello_prelude_passage.md`
S5.4 G5-G8): how a held figure's ranks move when the chord changes under it. Nothing is drawn; a bar nothing fits
refuses (L030, L021).

A chord is the set of pitch classes the bar SOUNDS -- the grid slot's `chord_pcs` on the compose path, which
carries a minor key's raised leading tone and an applied dominant's raised third -- so every pitch here is a
sounding pitch, and the plan's admits and these re-fits read the same definitions
(`solo_line_frame_walk.other_pitches`, `fall_voicings`, `bass_classes`; A007).

THE OTHER RANK of a pin passage (`HOLD`): O holds while it is admissible under the slice's `other` rule (G7);
otherwise it takes the admissible pitch nearest it, ties lower. A passage's first bar takes the admissible pitch
nearest the pin.

A FALL (`LEAST_MOTION`): a voicing is (bass, inner, upper, top), the bass and then the ranks the slice's `fall`
rule voices (`fall_voicings`: the chord's members one each -- or, where a free bass ENTERS on the chord's third
under `six_five`, the root, the fifth and the minor seventh, G12), rising, `spacing` semitones or more above it
(G5) and under the apex. A pinned bass is the passage's own. A FREE bass (the departure's, and each later
middle key's) stands only on a member that carries a voicing (G6). It ENTERS, on the passage's first bar,
on the pitch nearest `entry` (T + `departure_bass.near`) among those the `departure_bass.member` rule admits --
any such member (`nearest`), or the chord's third (`third`), G8 -- ties lower, and refuses if none carries a
voicing: never a fallback onto another member (L030). It then holds while it carries a voicing and otherwise moves
to the nearest member that does, ties lower. A passage's first bar takes the close voicing above its bass; every
later bar the voicing that moves least from the bar before -- ties to the most held notes, then the
lower voicing.

Both are pure functions of hashable arguments and memoized, since the surface census asks the same question of
every walk that reaches the same bar in the same state.
"""
from __future__ import annotations

from functools import lru_cache

from common.domain_frame import Passage
from common.note_event import midi_name
from common.domain_model_parts import PITCH_CLASSES
from composition_model.solo_line_frame_walk import bass_classes, fall_voicings, other_pitches

HOLD = "hold"                     # `passages.yaml` refit.other: the one rule `other_rank` implements
LEAST_MOTION = "least_motion"     # `passages.yaml` refit.fall: the one rule `fall_voicing` implements
Voicing = tuple[int, ...]         # (bass, inner, upper, top)


@lru_cache(maxsize=None)
def other_rank(*, members: frozenset[int], passage: Passage, bar: int, floor: int, apex: int, other: str,
               before: int | None) -> int:
    """O at `bar` of a pin passage under a chord of `members` by the `other` rule, after `before` (None on the
    passage's first bar)."""
    found = other_pitches(members=members, passage=passage, bar=bar, floor=floor, apex=apex, other=other)
    assert found, (
        f"{passage.role} bar {bar}: the chord {sorted(members)} leaves the other rank no pitch beside the pin "
        f"{midi_name(passage.pin)}; the walk admits a root only if its realised triad leaves one, so this chord "
        f"is not the one the walk admitted -- the grid and the plan disagree")
    if before in found:
        return before
    near = passage.pin if before is None else before
    return min(found, key=lambda pitch: (abs(pitch - near), pitch))


@lru_cache(maxsize=None)
def fall_voicing(*, members: frozenset[int], passage: Passage, floor: int, apex: int, entry: int, spacing: int,
                 member: str, fall: str, before: Voicing | None) -> Voicing:
    """A fall bar's voicing under a chord of `members` at `spacing` by the `fall` rule, after `before` (None on the
    passage's first bar); a free bass enters by the `member` rule nearest `entry`."""
    entering = passage.bass is None and before is None
    bass = passage.bass if passage.bass is not None else _free_bass(
        members=members, floor=floor, apex=apex, entry=entry, spacing=spacing, member=member, fall=fall,
        before=None if before is None else before[0])
    found = fall_voicings(members=members, bass=bass, entering=entering, apex=apex, spacing=spacing, fall=fall)
    assert found, (
        f"{passage.role}: the chord {sorted(members)} has no {fall} voicing over {midi_name(bass)} under the "
        f"apex {midi_name(apex)}; the walk admits a fall root only if its realised triad has one")
    if before is None:
        return (bass,) + found[0]
    return (bass,) + min(found, key=lambda v: (sum(abs(a - b) for a, b in zip(v, before[1:], strict=True)),
                                               -sum(a == b for a, b in zip(v, before[1:], strict=True)), v))


def _free_bass(*, members: frozenset[int], floor: int, apex: int, entry: int, spacing: int, member: str, fall: str,
               before: int | None) -> int:
    """A free bass: on entry the pitch nearest `entry` of the members `member` admits, among those with a voicing
    over them; then held while it carries one, else moved to the nearest member that does (G6, G8)."""
    pitches = [p for p in range(floor, apex) if p % PITCH_CLASSES in members  # lawcheck: L028 pitch-class fold
               and fall_voicings(members=members, bass=p, entering=before is None, apex=apex, spacing=spacing,
                                 fall=fall)]
    if before is None:
        classes = bass_classes(members=members, member=member)
        entering = [p for p in pitches if p % PITCH_CLASSES in classes]  # lawcheck: L028 pitch-class fold
        assert entering, (
            f"no {member} member {sorted(classes)} of the chord {sorted(members)} between {midi_name(floor)} and the "
            f"apex {midi_name(apex)} carries a voicing, so the free bass has nowhere to enter; the walk admits the "
            f"departure's first root only if one does, so this chord is not the one the walk admitted")
        return min(entering, key=lambda p: (abs(p - entry), p))
    assert pitches, f"no member of {sorted(members)} between {midi_name(floor)} and the apex carries a voicing"
    if before in pitches:
        return before
    return min(pitches, key=lambda p: (abs(p - before), p))
