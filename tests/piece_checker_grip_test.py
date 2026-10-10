"""The checker's SONORITY kinds (G3d, docs/Tier3_Design/scarlatti_grips/design.md S4.3): each reads a part's line note
AND the members struck with it (`checker.piece_checker_sonority`, through `theory.voice_line.voice_members`).

Must-reject (E007), one per kind, each on a fixture today's line-only reading passes: a grip out of compass ->
`range`; an unlicensed raised grip -> `unwarranted_chromatic`; an RH grip a 2nd from the LH bass, neither stepping on
-> `unresolved_struck_second`; an RH grip below the LH top -> `voice_crossing`; a shared key -> `voice_unison`; a grip
raised against the other hand's natural in the slot -> `cross_relation`; a weak-beat literal 2nd between a grip and a
leap-isolated note -> `exposed_second`. Each is shown silent on the same notes with the grip tones removed (the twin
the line reading sees). Accept: the struck-second twin that steps on through its next grip is silent; an LH grip in
parallel octaves with the RH line is NOT `parallel_perfect` (D013 is between voices, a grip tone is not a voice); an
UNMARKED member (the duetto's Device D double) is part of the sonority too.
"""
from fractions import Fraction

from checker.pair_scope import PAIR_DEFAULT
from checker import piece_checker
from checker.piece_checker_sonority import NO_MEMBERS, hands_cross, shared_key, sounding, steps_on_any
from common.domain import HarmonicGrid, HarmonicSlot, Note
from theory.voice_line import voice_members

_Q: Fraction = Fraction(1, 4)
_METRE: tuple[int, int] = (4, 4)
_WIDE: dict[int, tuple[int, int]] = {0: (36, 96), 1: (24, 84)}


def _n(pitch: int, beat: int, voice: int, *, grip: bool = False, key: str = "C") -> Note:
    return Note(pitch=pitch, onset=_Q * beat, duration=_Q, voice=voice, degree=1, local_key=key, grip=grip)


def _slot(*, key: str, numeral: str, function: str, chord: frozenset[int], raised: frozenset[int]) -> HarmonicSlot:
    return HarmonicSlot(start=Fraction(0), end=Fraction(4), local_key=key, function=function, numeral=numeral,
                        root_pc=min(chord), chord_pcs=chord, raised_natural_pcs=raised, is_dominant_prep=False)


def _c_tonic() -> HarmonicGrid:
    return HarmonicGrid(slots=(_slot(key="C", numeral="I", function="T", chord=frozenset({0, 4, 7}),
                                     raised=frozenset()),))


def _a_minor_dominant() -> HarmonicGrid:
    """A minor V (E G# B): raises G (natural pc 7) to G#."""
    return HarmonicGrid(slots=(_slot(key="Am", numeral="V", function="D", chord=frozenset({4, 8, 11}),
                                     raised=frozenset({7})),))


def _kinds(notes: list[Note], *, ranges: dict[int, tuple[int, int]] = _WIDE,
           grid: HarmonicGrid | None = None) -> set[str]:
    return {f.kind for f in piece_checker.check_piece(notes=notes, metre=_METRE, voice_ranges=ranges, harmonic_grid=grid,
                                        pairs=PAIR_DEFAULT)}


def _lines_only(notes: list[Note]) -> list[Note]:
    """The twin today's line reading sees: the grip tones removed."""
    return [n for n in notes if not n.grip]


def _fires(kind: str, notes: list[Note], **kw: object) -> None:
    assert kind in _kinds(notes, **kw), f"{kind} must fire on the sonority"
    assert kind not in _kinds(_lines_only(notes), **kw), f"{kind} must be silent on the lines alone (the twin)"


def check_a_grip_out_of_compass_is_range() -> None:
    """MUST REJECT: the RH strikes A3 under its E4, below the RH's range [60, 96]."""
    notes = [_n(64, 0, 0), _n(57, 0, 0, grip=True), _n(67, 1, 0), _n(48, 0, 1), _n(43, 1, 1)]
    _fires("range", notes, ranges={0: (60, 96), 1: (24, 72)})


def check_an_unlicensed_raised_grip_is_unwarranted() -> None:
    """MUST REJECT: a C#5 grip under E5 in C major's I, which raises nothing."""
    notes = [_n(76, 0, 0), _n(73, 0, 0, grip=True), _n(79, 1, 0), _n(48, 0, 1), _n(52, 1, 1)]
    _fires("unwarranted_chromatic", notes, grid=_c_tonic())


def _struck_second(*, next_top: int, next_grip: int | None) -> list[Note]:
    """RH E4 over a grip A3 struck against the LH's G3 (a 2nd), the LH leaping to C3."""
    rh = [_n(64, 0, 0), _n(57, 0, 0, grip=True), _n(next_top, 1, 0)]
    rh += [] if next_grip is None else [_n(next_grip, 1, 0, grip=True)]
    return rh + [_n(55, 0, 1), _n(48, 1, 1)]


def check_a_grip_struck_a_second_from_the_bass_unresolved_is_an_error() -> None:
    """MUST REJECT: A3 (grip) against G3 struck together; the RH moves to C5 alone, the LH leaps -- neither steps."""
    _fires("unresolved_struck_second", _struck_second(next_top=72, next_grip=None))


def check_the_struck_second_stepping_on_through_its_next_grip_is_silent() -> None:
    """The twin: the RH's next attack is G4 over a grip B3 -- the A3 steps on through the grip (a 2nd)."""
    assert "unresolved_struck_second" not in _kinds(_struck_second(next_top=67, next_grip=59))


def check_an_rh_grip_below_the_lh_top_is_a_crossing() -> None:
    """MUST REJECT: the RH's E3 grip under its E4 sounds below the LH's G3 (the envelope crosses)."""
    notes = [_n(64, 0, 0), _n(52, 0, 0, grip=True), _n(67, 1, 0), _n(55, 0, 1), _n(48, 1, 1)]
    _fires("voice_crossing", notes)


def check_a_shared_key_is_a_unison() -> None:
    """MUST REJECT: the RH's G3 grip is the key the LH strikes."""
    notes = [_n(64, 0, 0), _n(55, 0, 0, grip=True), _n(67, 1, 0), _n(55, 0, 1), _n(48, 1, 1)]
    _fires("voice_unison", notes)


def check_a_raised_grip_against_the_other_hand_s_natural_is_a_cross_relation() -> None:
    """MUST REJECT: A minor V: a G#4 grip under B4 while the LH sounds G3 natural in the same slot."""
    notes = [_n(71, 0, 0, key="Am"), _n(68, 0, 0, grip=True, key="Am"), _n(76, 1, 0, key="Am"),
             _n(52, 0, 1, key="Am"), _n(55, 1, 1, key="Am")]
    _fires("cross_relation", notes, grid=_a_minor_dominant())


def check_a_weak_beat_second_against_a_grip_is_exposed() -> None:
    """MUST REJECT: on beat 2 the RH's F4 grip (under C5) rubs the LH's E4, which leaps in from G3 and out to G3."""
    notes = [_n(67, 0, 0), _n(72, 1, 0), _n(65, 1, 0, grip=True), _n(74, 2, 0),
             _n(55, 0, 1), _n(64, 1, 1), _n(55, 2, 1)]
    _fires("exposed_second", notes)


def check_an_lh_grip_in_octaves_with_the_rh_line_is_not_a_parallel() -> None:
    """D013 is between voices: the LH's grip C4 -> D4 moves in octaves with the RH's C5 -> D5, its line in tenths."""
    notes = [_n(72, 0, 0), _n(74, 1, 0), _n(57, 0, 1), _n(60, 0, 1, grip=True), _n(59, 1, 1),
             _n(62, 1, 1, grip=True)]
    kinds = _kinds(notes)
    assert not kinds & {"parallel_perfect", "beat_octaves", "metric_parallels"}, kinds


def check_an_unmarked_member_is_part_of_the_sonority() -> None:
    """MUST REJECT: the duetto's Device D shape -- an UNMARKED tenth double in the LOWER part (its line reads the
    lowest) rising over the upper part's line -- crosses on the envelope."""
    notes = [_n(67, 0, 0), _n(69, 1, 0), _n(53, 0, 1), _n(69, 0, 1), _n(55, 1, 1)]
    assert "voice_crossing" in _kinds(notes)
    assert "voice_crossing" not in _kinds([n for n in notes if n.pitch != 69 or n.voice != 1])


def check_the_predicates() -> None:
    notes = [_n(64, 0, 0), _n(57, 0, 0, grip=True), _n(52, 0, 0, grip=True), _n(48, 0, 1)]
    members = voice_members(notes=notes)
    assert sounding(notes[0], members) == (64, 52, 57), "the line first, then the members in pitch order"
    assert sounding(notes[3], members) == (48,)
    assert sounding(notes[0], NO_MEMBERS) == (64,), "no members: the line-only reading"
    assert hands_cross((64, 52), (55,)) and not hands_cross((64, 57), (55,))
    assert shared_key((64, 55), (55,)) and not shared_key((64, 57), (55,))
    assert steps_on_any(nxt=(72, 59), pitch=57)
    assert not steps_on_any(nxt=(57,), pitch=57), "a repeat is no step (toccata.md S6s.9)"
    assert not steps_on_any(nxt=(72, 60), pitch=57)
