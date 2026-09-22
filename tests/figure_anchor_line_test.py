"""Falsifiable proof for the figure's ANCHOR line (`planner.figure_anchor_line`, #0415, operator
ruling 2026-09-22 "re-voice the figure's anchor").

The rule: a bass figure (and a root-opening family) opens on its root; an upper figure opens on a
third or fifth within an octave of its ear-tuned third -- never the root while one of those fits
-- choosing NOT the previous opening, then NOT the one two bars back, then the one nearest the
previous opening. Each check ships the fixture it must REJECT:

  * a pure proximity rule takes a COMMON TONE, restating the previous bar -- rejected by
    `check_a_common_tone_opening_is_never_restated`;
  * a proximity rule that sees only the previous bar returns E-D-E, bar 3 a copy of bar 1 -- the
    fault the blind ear named -- rejected by `check_the_neighbour_return_is_avoided`;
  * a rule that admits the root takes it when it is nearest -- rejected by
    `check_an_upper_figure_never_opens_on_its_root_while_a_third_or_fifth_fits`;
  * a line threaded globally continues from the OTHER hand -- rejected by
    `check_the_line_is_threaded_per_voice`;
  * a rule that admits any fifth opens a DIMINISHED chord on its tritone -- rejected by
    `check_a_diminished_chord_never_opens_on_its_fifth`.

All in C major, where diatonic position 35 is C5 (MIDI 72). Pitches below are written as
positions and read through the engine's own mapper, never as MIDI literals; the compass is wide
open unless a check narrows it, so only the rule decides.
"""
from common.constants import FIGURE_OPENING_BASS, FIGURE_OPENING_UPPER
from common.testing.dto_builders import a_slot
from planner.figure_anchor_line import AnchorBar, plan_anchor_offsets
from register.skeleton import key_pos_midi

_KEY: str = "C"
_PM = key_pos_midi(_KEY)
# The fifth below / above the seated root, as the rule names them (diatonic offsets).
_FIFTH_BELOW: int = -3
_FIFTH_ABOVE: int = 4
# Root pitch class -> (chord pcs): the diatonic triads this file spins.
_TRIADS: dict[int, frozenset[int]] = {
    0: frozenset({0, 4, 7}), 5: frozenset({5, 9, 0}), 7: frozenset({7, 11, 2}),
    9: frozenset({9, 0, 4}), 11: frozenset({11, 2, 5}),
}
_WIDE: tuple[int, int] = (0, 127)


def _bar(bar: int, *, root_pc: int, root_pos: int, voice: int = 0, revoices: bool = True,
         compass: tuple[int, int] = _WIDE) -> AnchorBar:
    return AnchorBar(
        bar=bar, voice=voice, revoices=revoices, root_pos=root_pos,
        slot=a_slot(root_pc=root_pc, chord_pcs=_TRIADS[root_pc]), frame_key=_KEY,
        up=0, down=0, inst_low=compass[0], inst_high=compass[1])


def _opening(ab: AnchorBar, offset: int) -> int:
    return _PM(ab.root_pos + offset)


def check_the_first_upper_bar_opens_on_the_third() -> None:
    """With no line behind it the bar opens where the ear tuned it: the third."""
    got = plan_anchor_offsets(bars=[_bar(1, root_pc=0, root_pos=35)])
    assert got == {1: FIGURE_OPENING_UPPER}, f"first bar must open on the third, got {got}"


def check_a_bass_figure_always_opens_on_its_root() -> None:
    """A figure that may not re-voice keeps its root in every bar -- even where a third would sit
    nearer the line (C5 -> F seated at F4: A4 is 3 away, the root F4 7 away)."""
    bars = [_bar(1, root_pc=0, root_pos=35, revoices=False),
            _bar(2, root_pc=5, root_pos=31, revoices=False)]
    got = plan_anchor_offsets(bars=bars)
    assert set(got.values()) == {FIGURE_OPENING_BASS}, f"a bass figure must stay on its root: {got}"


def check_the_next_bar_opens_on_the_member_nearest_the_last() -> None:
    """C (seat 35) opens on its third, E (pos 37). Over F seated at pos 38 the members are A
    (pos 40, 5 semitones up), C above (pos 42, 8 up) and C below (pos 35, 4 down): the fifth BELOW
    the seat is nearest, not the ear-tuned third."""
    got = plan_anchor_offsets(bars=[_bar(1, root_pc=0, root_pos=35),
                                    _bar(2, root_pc=5, root_pos=38)])
    assert got[2] == _FIFTH_BELOW, f"F must open on the C below its seat (the fifth below), got offset {got[2]}"


def check_a_common_tone_opening_is_never_restated() -> None:
    """THE REJECT FIXTURE for proximity. C (seat 35) opens on E (pos 37); A minor seated at pos 33
    offers C (pos 35), E (pos 37 -- the fifth above, the COMMON TONE, distance 0) and E an octave
    lower (pos 30). A nearest-member rule takes pos 37 and the bar restates the one before; the
    rule must not, and takes the next nearest, the third."""
    bars = [_bar(1, root_pc=0, root_pos=35), _bar(2, root_pc=9, root_pos=33)]
    got = plan_anchor_offsets(bars=bars)
    assert _opening(bars[1], got[2]) != _opening(bars[0], got[1]), (
        f"bar 2 re-struck the common tone {_opening(bars[0], got[1])}: {got}")
    assert got[2] == FIGURE_OPENING_UPPER, f"the nearest other member is the third, C: {got}"


def check_the_neighbour_return_is_avoided() -> None:
    """THE REJECT FIXTURE for the ear's named fault, "bar 3 is a copy of bar 1". C (seat 35) opens
    on E (pos 37) -> G seated at pos 32 offers B (34), D (36) and D below (29): D (36) is nearest.
    Back to C at 35 (E 37, G 39, G below 32): E (37) is nearest D -- and it is bar 1's opening. A
    rule that sees only the previous bar returns there; this one must go on to G (39)."""
    bars = [_bar(1, root_pc=0, root_pos=35), _bar(2, root_pc=7, root_pos=32),
            _bar(3, root_pc=0, root_pos=35)]
    got = plan_anchor_offsets(bars=bars)
    assert _opening(bars[1], got[2]) == _PM(36), f"G must open on D (pos 36): {got}"
    assert _opening(bars[2], got[3]) != _opening(bars[0], got[1]), (
        f"bar 3 returned to bar 1's opening {_opening(bars[0], got[1])}: {got}")
    assert got[3] == _FIFTH_ABOVE, f"bar 3 must open on the G above its seat (the fifth above): {got}"


def check_an_upper_figure_never_opens_on_its_root_while_a_third_or_fifth_fits() -> None:
    """THE REJECT FIXTURE for the 2026-08-05 guard. G seated at pos 32 opens on B (34, the third).
    Over C seated at 35 the ROOT is one semitone above B -- nearer than G (32), E (37) or G (39).
    A rule admitting the root takes it and pushes the bass off; this one must not."""
    bars = [_bar(1, root_pc=7, root_pos=32), _bar(2, root_pc=0, root_pos=35)]
    got = plan_anchor_offsets(bars=bars)
    assert got[1] == FIGURE_OPENING_UPPER, f"G must open on its third: {got}"
    assert got[2] != FIGURE_OPENING_BASS, f"an upper figure opened on its root: {got}"


def check_the_root_is_named_only_when_the_compass_admits_no_third_or_fifth() -> None:
    """The compass decides, and the plan says so. A cell of no reach at position p needs
    [p-2, p+2] in compass. Seated at 35, the root spans positions 33..37, the third 35..39, the
    fifth below 30..34 and the fifth above 37..41, so a compass of exactly [pos 33, pos 37]
    admits the root alone."""
    got = plan_anchor_offsets(bars=[_bar(1, root_pc=0, root_pos=35, compass=(_PM(33), _PM(37)))])
    assert got == {1: FIGURE_OPENING_BASS}, f"only the root fits this compass: {got}"


def check_the_line_is_threaded_per_voice() -> None:
    """THE REJECT FIXTURE for a global thread (#0333). Voice 0 opens C (seat 35) on E (pos 37);
    voice 1 then opens a bar on C at pos 42. Voice 0's next bar, G seated at 39 (B 41, D 43, D below
    36), continues from ITS OWN E -- D below (36, 2 semitones) -- not from the other hand's C at 42,
    which would pick B (41, 1 semitone)."""
    bars = [_bar(1, root_pc=0, root_pos=35),
            _bar(2, root_pc=0, root_pos=42, voice=1, revoices=False),
            _bar(3, root_pc=7, root_pos=39)]
    got = plan_anchor_offsets(bars=bars)
    assert _opening(bars[2], got[3]) == _PM(36), f"voice 0 must continue from its own E: {got}"


def check_a_diminished_chord_never_opens_on_its_fifth() -> None:
    """THE REJECT FIXTURE for the tritone. C (seat 35) opens on E (pos 37). B diminished seated at
    pos 34 offers its third D (36, 2 semitones from E) and its fifth F above (38, ONE semitone) --
    the nearest member, and a TRITONE over B. A rule admitting any fifth takes F and the peer's root
    under it would be a dissonance; the diminished chord must keep its third."""
    bars = [_bar(1, root_pc=0, root_pos=35), _bar(2, root_pc=11, root_pos=34)]
    got = plan_anchor_offsets(bars=bars)
    assert got[2] == FIGURE_OPENING_UPPER, f"B diminished opened off its third: {got}"
