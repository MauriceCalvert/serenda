"""The grip CANDIDATES at one planned onset (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S6.5).

A candidate is built at diatonic positions from the line note's own (in its bar's minting key): the RIGHT hand below
its line -- third, sixth, octave, fifth (dyads); the LEFT hand above its bass -- octave, third, fifth, sixth and the
close triads 5/3, 6/3, 6/4, every tone a chord member. Each tone sounds at its slot window's mode
(`emission.grip_emit.window_pitch`, the emission's own window). A candidate is DROPPED, its reason counted, when:

- `class`: its sounding pitches are not the class it was built as (`common.grip_classes`, the mined class: a diminished
  third is no third) -- so it is priced under exactly the class Scarlatti's grips were counted as;
- `member`: a right-hand tone off the slot chord under a member line note (a non-member grip is admitted only as the
  parallel passing third or sixth of a non-member line note), or any left-hand tone off the chord;
- `warrant`: a tone the checker's harmonic warrant does not license, with its line note's ascent (`unwarranted_
  chromatic`, an ERROR; `piece_checker_chromatic._ascent_slot`);
- `reach`: the hand cannot hold line + tones (`ActuatorReach.can_hold`: 3 keys, span 12, its compass; playability);
- `unmeasured`: the corpus never wrote that class in that context (probability 0: no ranking can price it).

The survivors carry their STYLE in nats (S6.6 S): right hand -log P(interval | line role) - log P(class relation to the
passage class); left hand -log P(shape | band(bass)) (its class relation to the previous grip is the search's) --
except the left hand's TARGET (ruling D2, 2026-10-09): the shape the planner's uniform `Planned.u` maps to through
P(shape | band) (`GripStyle.target`) costs 0 and is marked `target`, so the struck shapes follow the measured mix
instead of each band's mode; a target that is dropped here, or loses on warnings or unstruck onsets, yields to the
next best by the costs above. A tone's degree is its chord LETTER (S3.3, `theory.chord_letters`; a passing tone its
position's letter) read in the span's stamped key, so it engraves its own letter whatever key the bar was minted in;
an OCTAVE grip carries its line note's own degree, so it engraves the line's letter.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

from checker.piece_checker_chromatic import _ascent_slot
from common.constants import NOTE_LETTERS
from common.domain import HarmonicSlot
from common.domain_grip_plan import GripStyle
from common.grip_classes import OTHER, ROLES, band, chord_role, lower_shape, upper_interval
from emission.grip_emit import window_pitch
from theory.chord_letters import letter_degree, member_letters
from theory.grid_harmony import slot_at
from theory.grid_harmony_warrant import pitch_is_licit
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_of_midi, diatonic_pos_to_midi, parse_key

from surface.surface_grip_context import GripScene, Planned

_UPPER: tuple[tuple[str, tuple[int, ...]], ...] = (("third", (-2,)), ("sixth", (-5,)), ("octave", (-7,)),
                                                   ("fifth", (-4,)))
_LOWER: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("octave", (7,)), ("third", (2,)), ("fifth", (4,)), ("sixth", (5,)),
    ("triad_53", (2, 4)), ("triad_63", (2, 5)), ("triad_64", (3, 5)))
_PASSING: frozenset[str] = frozenset({"third", "sixth"})
_OCTAVE: str = "octave"
_PCS: int = 12
_LETTERS: int = 7


@dataclass(frozen=True)
class Candidate:
    """One grip: its class name, its tones' sounding pitches, naturals and degrees, its style cost in nats, and whether
    it is the left hand's planned target shape (its whole style cost, class relation included, is 0)."""
    name: str
    tones: tuple[int, ...]
    naturals: tuple[int, ...]
    degrees: tuple[int, ...]
    style: float
    target: bool = False


def line_role(*, pc: int, slot: HarmonicSlot) -> str:
    """The line note's role in the slot chord (the mined table's context), `other` off the chord: the one role reading
    (`common.grip_classes.chord_role`, the miner's too) on the slot chord's members, each member's role its stacked-
    third letter above the root letter (`theory.chord_letters.member_letters`: 0, 2, 4, 6 letters up -> root, third,
    fifth, seventh; an odd step, a 2nd or a 4th, has no mined role)."""
    letters: dict[int, int] = member_letters(slot=slot)
    members: dict[int, str] = {}
    for member, letter in letters.items():
        step: int = (letter - letters[slot.root_pc]) % _LETTERS  # lawcheck: L028 letter wrap
        members[(member - slot.root_pc) % _PCS] = ROLES[step // 2] if step % 2 == 0 else OTHER  # lawcheck: L028 pc wrap
    return chord_role(pc=pc, reference_pc=slot.root_pc, members=members)


def _rejection(*, scene: GripScene, planned: Planned, name: str, tones: tuple[int, ...], slot: HarmonicSlot,
               style: float) -> str:
    """Why the candidate is dropped ("" when it survives)."""
    line = scene.lines[planned.voice][planned.idx]
    pitches: tuple[int, ...] = tuple(sorted(tones + (line.pitch,)))
    built: str = upper_interval(line=line.pitch, pitches=pitches) if planned.upper else lower_shape(pitches)
    passing: bool = planned.upper and name in _PASSING and line.pitch % _PCS not in slot.chord_pcs
    into = _ascent_slot(scene.lines[planned.voice], planned.idx, scene.grid)
    checks: tuple[tuple[bool, str], ...] = (
        (built != name, "class"),
        (not passing and any(t % _PCS not in slot.chord_pcs for t in tones), "member"),
        (not all(pitch_is_licit(t, slot, into_slot=into) for t in tones), "warrant"),
        (not scene.hands[planned.voice].can_hold(pitches), "reach"),
        (not math.isfinite(style), "unmeasured"))
    return next((why for hit, why in checks if hit), "")


def _style(*, planned: Planned, name: str, style: GripStyle, line_pitch: int, slot: HarmonicSlot,
           target: str) -> float:
    """The candidate's style in nats; infinite where the corpus never wrote it; 0 for the left hand's target."""
    if not planned.upper and name == target:
        return 0.0
    if planned.upper:
        kept: float = style.upper_kept if name == planned.cls else 1 - style.upper_kept
        p: float = style.share(upper=True, row=line_role(pc=line_pitch % _PCS, slot=slot), column=name) * kept
    else:
        p = style.share(upper=False, row=band(line_pitch), column=name)
    return -math.log(p) if p > 0 else math.inf


def candidates(*, scene: GripScene, planned: Planned, style: GripStyle, stamp_key: str,
               ) -> tuple[tuple[Candidate, ...], Counter[str]]:
    """The surviving candidates at *planned* in build order, and the count of every dropped one by reason."""
    line = scene.lines[planned.voice][planned.idx]
    key: str = scene.frame.melody_frame.local_keys[planned.bar]
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    natural: int = scene.naturals[planned.voice][planned.idx]
    pos: int | None = diatonic_pos_of_midi(midi=natural, root_pc=root_pc, scale=scale)
    assert pos is not None, f"line note natural {natural} is no degree of its minting key {key}: not a natural"
    slot: HarmonicSlot = slot_at(grid=scene.grid, onset=line.onset)
    assert planned.upper or planned.u is not None, (
        f"left-hand grip at line index {planned.idx} carries no target uniform: the grip plan draws one per left-hand "
        f"grip onset (GripPlan.lower_u, ruling D2)")
    target: str = "" if planned.upper else style.target(band=band(line.pitch), u=planned.u)
    kept: list[Candidate] = []
    dropped: Counter[str] = Counter()
    for name, steps in _UPPER if planned.upper else _LOWER:
        nats: tuple[int, ...] = tuple(diatonic_pos_to_midi(pos=pos + k, root_pc=root_pc, scale=scale) for k in steps)
        tones: tuple[int, ...] = tuple(window_pitch(natural=n, onset=line.onset, attacks=scene.attacks, grid=scene.grid)
                                       for n in nats)
        cost: float = _style(planned=planned, name=name, style=style, line_pitch=line.pitch, slot=slot,
                             target=target)
        why: str = _rejection(scene=scene, planned=planned, name=name, tones=tones, slot=slot, style=cost)
        if why:
            dropped[why] += 1
            continue
        letters = [(NOTE_LETTERS.index(key[0]) + (pos + k) % _LETTERS) % _LETTERS for k in steps]  # lawcheck: L028 letter wrap
        member: dict[int, int] = member_letters(slot=slot) if all(t % _PCS in slot.chord_pcs for t in tones) else {}
        # An OCTAVE grip carries its line note's own degree (S3.3), so it engraves the line's letter exactly as the
        # line does (both stamped in the span's key); every other tone its chord letter, a passing tone its position's.
        degrees = (line.degree,) if name == _OCTAVE else tuple(
            letter_degree(letter=member.get(t % _PCS, lt), local_key=stamp_key) for t, lt in zip(tones, letters))
        kept.append(Candidate(name=name, tones=tones, naturals=nats, degrees=degrees, style=cost,
                              target=not planned.upper and name == target))
    return tuple(kept), dropped
