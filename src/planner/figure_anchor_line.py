"""The PLANNER's per-bar figure ANCHOR line: which chord member each bar's spun figure OPENS on.

**Operator ruling 2026-09-22, "RE-VOICE THE FIGURE'S ANCHOR"** (#0415 owns the build; the ruling is
pasted in #0414/#0417/#0435/#0515): stop hard-anchoring the figure to one chord member and anchor it
on root / third / fifth -- the sub-octave lever `register_authority.md` S2 names. Bach's median
per-bar register move in the WTC preludes is 2.46 st against our 5.00, and 5.00 IS the
falling-fifths root motion: the seat moves with the root and the figure opens a fixed distance above
it, so no octave logic can reach Bach (`figure_register_trajectory`'s own table). S13.7 and S13.14
are NOT reversed: the OCTAVE stays exactly the trajectory's (the register DP is never given the
figure); this module decides only which member of the chord seated there the bar opens on.

THE RULE, per spun bar, per figure voice, in bar order:

* A BASS figure opens on the root, and so does a root-opening family (`ROOT_OPENING_FAMILIES`,
  #0329): the root belongs to the lower voice (2026-08-05), and the root-pin wire (#0381) relies on
  a bass figure stating it.
* An UPPER figure opens on a THIRD or a PERFECT FIFTH lying within an octave of its ear-tuned
  opening (the third above the seated root, `FIGURE_OPENING_UPPER`): the fifth below the seated
  root, that third, or the fifth above it. Never the root (2026-08-05: an upper figure on it pushed
  the bass off the root, 1.7% of bars). Never a DIMINISHED (or augmented) fifth: a diminished
  chord keeps its third. Each only where its whole cell is born in compass -- the rotation's own
  test, `register.seat_window.anchor_cell_fits`, so the plan cannot name an opening the rotation
  drops.
* Among those: NOT the pitch this voice's previous figure bar opened on, then NOT the one two bars
  back, then the one NEAREST the previous opening (the voice-leading: the next bar anchors on the
  nearest chord member), then the one nearest the ear-tuned third, then the lower.

WHY THE TWO EXCLUSIONS, and they are the part a register rule alone gets wrong. The figure is one
invariant cell tiled from its opening, so a bar that opens where an earlier bar of the same cell
opened IS that bar (#0415's premise, byte-identical by construction). A proximity rule prefers a
COMMON TONE -- distance zero -- and a common-tone opening restates the bar before it; its neighbour
return (E-D-E) restates the bar two back, which is the fault the blind ear named first: *"bar 3 is
a copy of bar 1"*. Bach's openings do neither in 8 of the 20 `motion_preludes` pieces, and each
alone in 12 (running voice, bar openings: same pitch as the previous bar 48/312 pooled, as two bars
back 32/235, and both pooled rates are carried by 846/847/872, whose figure is re-derived from each
chord so a shared opening does not replay the bar). His median opening move is 3.00 st.

IT DOES NOT SHIP ALONE. Under a figure on the fifth the chord root is a PERFECT fifth below it,
and the moving peer ranked every third and sixth above a perfect interval on its pinned downbeat,
so it left the root in 88 of 88 such bars (build `a38812a80`, reverted). The peer's pinned key now
ranks only a DISSONANCE above the root (`realizer.spun_peer._ranked_peer_positions`); the two are
one change.

WHY ONLY A PERFECT FIFTH. A diminished chord's fifth is a TRITONE over its root. A figure opening
on it hammers the flattened fifth as the bar's pivot -- the 'turkish' bar the operator refused
(planner_authority.md S12.6) -- and the root a tritone under it is a DISSONANCE, which the peer's
pinned key rightly refuses: the combined build (`ec563f249`, reverted) opened 17 diminished chords
on their fifth and the peer stated the root under 0 of them, where it stated it under 70 of 71
perfect fifths, and that alone failed the 2026-08-05 guard (0.797 against 0.82). The ruling's
"root / third / fifth" is the triad whose fifth is perfect (`register_authority.md` S2, S4.3).

WHAT IT CANNOT DO. It bounds the anchor to the chord members around an octave the trajectory
already chose, so a returning chord approached along the same path still opens where it opened
before: the line removes the static and neighbour returns, not every recurrence. And it is a
choice among chord tones, never a change to the cell (2026-07-13 and SCREEN AT THE DRAW stand).

Determinism (A005): integer arithmetic over the plan; no RNG.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.constants import FIGURE_OPENING_BASS, FIGURE_OPENING_UPPER
from common.domain import HarmonicSlot
from register.seat_window import anchor_cell_fits
from register.skeleton import _root_degree_in_frame, key_pos_midi
from theory.grid_harmony import chord_degrees_in_frame

# The chord members an UPPER figure may open on, as diatonic offsets above its seated root, beside
# the ear-tuned third (`FIGURE_OPENING_UPPER`): the fifth BELOW the root and the fifth ABOVE it --
# the members within an octave of the third, the root excluded (2026-08-05). The fifth below is
# already in the rotation's kept set; the fifth above is voiced there by `_planned_rotation`.
_FIFTH_BELOW: int = -3
_FIFTH_ABOVE: int = 4
# Degrees in a diatonic octave -- the modulus a member offset wraps on to name its scale degree.
_DIATONIC_DEGREES: int = 7
# A PERFECT fifth in semitones, and the chromatic octave its pitch class wraps on: a fifth opening is
# admitted only where the root's perfect fifth is a chord tone -- never a diminished chord's tritone.
_PERFECT_FIFTH_SEMITONES: int = 7
_CHROMATIC_PCS: int = 12


@dataclass(frozen=True)
class AnchorBar:
    """One spun bar as the anchor line reads it: the figure's voice, whether it may re-voice (an
    upper figure outside the root-opening families), its seated root, the chord, and what compass
    its cell must be born in."""
    bar: int
    voice: int
    revoices: bool
    root_pos: int
    slot: HarmonicSlot
    frame_key: str
    up: int
    down: int
    inst_low: int
    inst_high: int


def plan_anchor_offsets(*, bars: list[AnchorBar]) -> dict[int, int]:
    """bar -> the diatonic offset above the seated root the bar's figure opens on, for every bar in
    *bars* (spun bars, in bar order). The line is threaded PER VOICE (#0333): a hand that takes the
    figure back continues from its own last opening, never from the other hand's."""
    history: dict[int, list[int]] = {}
    out: dict[int, int] = {}
    for ab in bars:
        offset: int = _choose(ab=ab, history=history.get(ab.voice, [])) if ab.revoices else (
            FIGURE_OPENING_BASS)
        history.setdefault(ab.voice, []).append(key_pos_midi(ab.frame_key)(ab.root_pos + offset))
        out[ab.bar] = offset
    return out


def _members(ab: AnchorBar) -> list[int]:
    """The offsets an upper figure may open on here: third, fifth below, fifth above -- each a
    member of THIS chord (a declared raise read as the speller reads it) whose cell is born in
    compass, and a fifth only where the chord's fifth is PERFECT (a diminished chord keeps its
    third). Empty only where the compass admits none of them."""
    chord: frozenset[int] = chord_degrees_in_frame(
        slot=ab.slot, frame_key=ab.frame_key, declared_only=True)
    root_degree: int = _root_degree_in_frame(slot=ab.slot, frame_key=ab.frame_key)
    perfect: bool = (
        ab.slot.root_pc + _PERFECT_FIFTH_SEMITONES) % _CHROMATIC_PCS in ab.slot.chord_pcs
    return [
        o for o in ((FIGURE_OPENING_UPPER, _FIFTH_BELOW, _FIFTH_ABOVE) if perfect
                    else (FIGURE_OPENING_UPPER,))
        if (root_degree - 1 + o) % _DIATONIC_DEGREES + 1 in chord
        and anchor_cell_fits(pos=ab.root_pos + o, up=ab.up, down=ab.down, inst_low=ab.inst_low,
                             inst_high=ab.inst_high, pos_midi=key_pos_midi(ab.frame_key))
    ]


def _choose(*, ab: AnchorBar, history: list[int]) -> int:
    """The bar's opening offset by the rule in the module docstring. Where the compass admits no
    third or fifth the root is named: the compass has made the decision, and the plan states it
    rather than pretending otherwise (the same L021 stance as `_seated_root`'s empty leash)."""
    members: list[int] = _members(ab)
    if not members:
        return FIGURE_OPENING_BASS
    pitch = key_pos_midi(ab.frame_key)
    third: int = pitch(ab.root_pos + FIGURE_OPENING_UPPER)
    prev: int | None = history[-1] if history else None
    before: int | None = history[-2] if len(history) > 1 else None
    return min(members, key=lambda o: (
        pitch(ab.root_pos + o) == prev, pitch(ab.root_pos + o) == before,
        abs(pitch(ab.root_pos + o) - (third if prev is None else prev)),
        abs(pitch(ab.root_pos + o) - third), pitch(ab.root_pos + o)))
