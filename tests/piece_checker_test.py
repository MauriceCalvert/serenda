"""Mutation fixtures for the piece-level checker (acceptance criterion 2).

Every check ships with at least one fixture it must REJECT -- a checker
that has never failed proves nothing. The clean fixture must produce
zero faults; each mutation flips exactly one property and must produce
at least one fault of the right kind.
"""

from fractions import Fraction

from common.domain import Note
from checker.piece_checker import (
    PieceFault,
    PieceSpan,
)
from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT, PairScope, formation_scope
from common.formation_load import load_formation
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest's python_functions = check_* would otherwise collect the imported function itself as a test.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from checker.piece_checker import find_pair_parallels as _find_pair_parallels
from checker.piece_checker import for_simultaneous_pairs as _for_simultaneous_pairs
from checker.piece_checker import VerticalPair


METRE: tuple[int, int] = (4, 4)
Q: Fraction = Fraction(1, 4)   # crotchet
H: Fraction = Fraction(1, 2)   # minim
E: Fraction = Fraction(1, 8)   # quaver
S: Fraction = Fraction(1, 16)  # semiquaver
T: Fraction = Fraction(1, 32)  # demisemiquaver


def _n(pitch: int, onset: Fraction, duration: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def _on(formation: str) -> PairScope:
    """The pair input of the shipped formation *formation*: the body topology the #0103 fixtures below scope by."""
    return formation_scope(load_formation(formation))


# A formation's pair input has no default range, so the body-scoped fixtures bound every voice by the harpsichord
# compass the scoring-free default gives the rest.
_COMPASS: dict[int, tuple[int, int]] = {v: (29, 89) for v in range(3)}


def _kinds(faults: list[PieceFault]) -> set[str]:
    return {f.kind for f in faults}


# ---------------------------------------------------------------------------
# Clean fixture -- one bar of note-against-note consonances in C
# ---------------------------------------------------------------------------


def _clean_bar() -> list[Note]:
    """Upper: C5 B4 A4 G4 / lower: E4 G4 F4 E4 -- thirds and sixths,
    contrary or oblique into every perfect-free pair."""
    upper: list[Note] = [
        _n(72, Fraction(0), Q, 0),
        _n(71, Q, Q, 0),
        _n(69, H, Q, 0),
        _n(67, Q * 3, Q, 0),
    ]
    lower: list[Note] = [
        _n(64, Fraction(0), Q, 1),
        _n(67, Q, Q, 1),
        _n(65, H, Q, 1),
        _n(64, Q * 3, Q, 1),
    ]
    return upper + lower


def check_clean_piece_has_zero_faults() -> None:
    faults: list[PieceFault] = _check_piece(
        notes=_clean_bar(),
        metre=METRE,
        spans=[PieceSpan(name="all", start=Fraction(0), end=Fraction(1))],
    )
    assert faults == [], f"Clean fixture must pass, got: {faults}"


# ---------------------------------------------------------------------------
# Mutation: parallel fifths at attack points
# ---------------------------------------------------------------------------


def check_rejects_parallel_fifths() -> None:
    """C5/F4 -> D5/G4: two perfect fifths in similar motion."""
    notes: list[Note] = [
        _n(72, Fraction(0), Q, 0),
        _n(74, Q, Q, 0),
        _n(65, Fraction(0), Q, 1),
        _n(67, Q, Q, 1),
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "parallel_perfect" in _kinds(faults), f"Expected parallel fifths, got {faults}"


def check_rejects_parallel_octaves() -> None:
    notes: list[Note] = [
        _n(72, Fraction(0), Q, 0),
        _n(74, Q, Q, 0),
        _n(60, Fraction(0), Q, 1),
        _n(62, Q, Q, 1),
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "parallel_perfect" in _kinds(faults), f"Expected parallel octaves, got {faults}"


def check_rejects_parallels_hidden_from_attack_only_checking() -> None:
    """The D013 case attack-only checking misses.

    upper: B4(0, 1/4)  C5(1/4, 1/4)  D5(1/2, 1/4)
    lower: F4(0, 1/2)                G4(1/2, 1/4)

    Common offsets: 0, 1/4, 1/2. At 1/4 the lower voice does not
    attack -- it sustains F4 under the upper's C5, sounding a perfect
    fifth. At 1/2 both voices have moved (C5->D5, F4->G4) into another
    perfect fifth: parallel fifths between adjacent common offsets
    1/4 -> 1/2. An attack-point checker pairs the lower voice's attacks
    (0 and 1/2) and never sees the fifth at 1/4 at all.

    (The fixture also contains a B4/F4 tritone on beat 1 -- a separate
    unprepared_dissonance fault; this test asserts only on the
    parallel_perfect kind.)
    """
    notes: list[Note] = [
        _n(71, Fraction(0), Q, 0),       # B4
        _n(72, Q, Q, 0),                 # C5
        _n(74, H, Q, 0),                 # D5
        _n(65, Fraction(0), H, 1),       # F4 sustains through 1/4
        _n(67, H, Q, 1),                 # G4
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    parallel: list[PieceFault] = [f for f in faults if f.kind == "parallel_perfect"]
    assert len(parallel) >= 1, (
        f"Expected the sustain-masked parallel fifth (D013), got {faults}"
    )
    assert any(f.onset == H for f in parallel), (
        f"Parallel must be reported at the second offset (1/2), got {parallel}"
    )


# ---------------------------------------------------------------------------
# find_pair_parallels: the shared at-source detector the generators call
# (#0023/#0028). Same authority as check_piece's pair walk, over two
# explicit voice note-lists.
# ---------------------------------------------------------------------------


def check_find_pair_parallels_rejects_parallel_fifths() -> None:
    """C5/F4 -> D5/G4 passed as two separate voice lists."""
    a: list[Note] = [_n(72, Fraction(0), Q, 0), _n(74, Q, Q, 0)]
    b: list[Note] = [_n(65, Fraction(0), Q, 1), _n(67, Q, Q, 1)]
    faults: list[PieceFault] = _find_pair_parallels(a_notes=a, b_notes=b)
    assert faults and all(f.kind == "parallel_perfect" for f in faults), (
        f"Expected the shared detector to reject parallel fifths, got {faults}"
    )


def check_find_pair_parallels_catches_sustain_masked_case() -> None:
    """The D013 sustain-masked case (the leak class the generators'
    attack-sampled gates miss): the lower voice sustains under a moving
    upper voice, then both move into a second fifth. Detected at the
    common offset that is not an attack of the sustaining voice.

    upper: B4 C5 D5 (quavers); lower: F4 (half) G4 (quarter)."""
    a: list[Note] = [
        _n(71, Fraction(0), Q, 0), _n(72, Q, Q, 0), _n(74, H, Q, 0),
    ]
    b: list[Note] = [_n(65, Fraction(0), H, 1), _n(67, H, Q, 1)]
    faults: list[PieceFault] = _find_pair_parallels(a_notes=a, b_notes=b)
    assert any(f.kind == "parallel_perfect" and f.onset == H for f in faults), (
        f"Expected the sustain-masked parallel fifth at 1/2, got {faults}"
    )


def check_find_pair_parallels_accepts_clean_pair() -> None:
    """Thirds and sixths in contrary/oblique motion -- no parallel."""
    upper: list[Note] = _clean_bar()[:4]
    lower: list[Note] = _clean_bar()[4:]
    faults: list[PieceFault] = _find_pair_parallels(a_notes=upper, b_notes=lower)
    assert faults == [], f"Clean pair must pass the shared detector, got {faults}"


def check_accepts_oblique_motion_into_fifth() -> None:
    """A sustained voice under a moving voice never makes a parallel."""
    notes: list[Note] = [
        _n(72, Fraction(0), Q, 0),   # C5
        _n(74, Q, Q, 0),             # D5 (P5 over the sustained G4? no: D5/G4 = 7)
        _n(67, Fraction(0), H, 1),   # G4 sustains: C5/G4=5 then D5/G4=7 -- oblique
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "parallel_perfect" not in _kinds(faults), f"Oblique flagged: {faults}"


# ---------------------------------------------------------------------------
# The simultaneous-pair applicator (Strasheela ForSimultaneousPairs,
# docs/Tier3_Design/strasheela.md S2.3). The context selection -- which
# pairs, which common offsets -- lives here for every vertical rule.
# ---------------------------------------------------------------------------


def check_applicator_visits_sustain_masked_offset() -> None:
    """The applicator's falsifiable obligation: it must hand a rule the
    common offset where only ONE voice attacks (the sustaining voice's
    non-attack point). If it ever reverted to attack-only sampling the
    sustain offset 1/4 would vanish and this fails -- the #0023/#0028 leak.

    upper: B4(0) C5(1/4) D5(1/2); lower: F4(0, held to 1/2) G4(1/2)."""
    by_voice: dict[int, list[Note]] = {
        0: [_n(71, Fraction(0), Q, 0), _n(72, Q, Q, 0), _n(74, H, Q, 0)],
        1: [_n(65, Fraction(0), H, 1), _n(67, H, Q, 1)],
    }
    seen: list[Fraction] = []

    def probe(verticals: list[VerticalPair]) -> list[PieceFault]:
        seen.extend(vp.t for vp in verticals)
        return []

    _for_simultaneous_pairs(by_voice=by_voice, rule=probe)
    assert seen == [Fraction(0), Q, H], (
        f"applicator must visit the sustain-masked offset 1/4 (attack-only "
        f"sampling regression if 1/4 is absent); saw {seen}"
    )


def check_applicator_dedups_voice_pairs_canonical_first() -> None:
    """Each unordered voice pair is visited once, higher voice (lower
    index) canonical-first -- the de-dup three sites used to restate."""
    by_voice: dict[int, list[Note]] = {
        0: [_n(72, Fraction(0), Q, 0)],
        1: [_n(67, Fraction(0), Q, 1)],
        2: [_n(60, Fraction(0), Q, 2)],
    }
    pairs: list[tuple[int, int]] = []

    def probe(verticals: list[VerticalPair]) -> list[PieceFault]:
        pairs.extend((vp.va, vp.vb) for vp in verticals[:1])
        return []

    _for_simultaneous_pairs(by_voice=by_voice, rule=probe)
    assert pairs == [(0, 1), (0, 2), (1, 2)], (
        f"de-dup/canonical order wrong: {pairs}"
    )


# ---------------------------------------------------------------------------
# Mutation: unprepared strong-beat dissonance (R015)
# ---------------------------------------------------------------------------


def check_rejects_leapt_into_strong_beat_dissonance() -> None:
    """Upper leaps into a seventh on beat 3 and leaps away."""
    notes: list[Note] = [
        _n(72, Fraction(0), H, 0),   # C5 over E4: m6, fine on beat 1
        _n(76, H, Q, 0),             # E5 over F4: maj7 on beat 3, leapt into
        _n(72, Q * 3, Q, 0),         # leaps away
        _n(64, Fraction(0), H, 1),   # E4
        _n(65, H, H, 1),             # F4
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "unprepared_dissonance" in _kinds(faults), (
        f"Expected unprepared strong-beat dissonance, got {faults}"
    )


def check_accepts_suspension_resolving_down() -> None:
    """4-3 suspension: upper holds C5 over G4->G4... lower moves to D4
    making a 7th... Construct: upper C5 held from beat 2 into beat 3
    over lower D4, then resolves down to B4 (step).

    beat 1: C5/E4 (m6 ok). lower: E4(0, 1/2) D4(1/2, 1/4) E4(3/4, 1/4)
    upper: C5(0, 3/4) B4(3/4, 1/4)
    beat 3 (1/2): C5 sustained over D4: interval 10 (m7) -- dissonant,
    upper sustains and resolves DOWN by step at 3/4. Legal suspension.
    """
    notes: list[Note] = [
        _n(72, Fraction(0), Q * 3, 0),  # C5 held through beat 3
        _n(71, Q * 3, Q, 0),            # resolves down to B4
        _n(64, Fraction(0), H, 1),      # E4
        _n(62, H, Q, 1),                # D4 under the held C5: m7
        _n(64, Q * 3, Q, 1),            # back to E4 (B4/E4 = P5 arrival)
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "unprepared_dissonance" not in _kinds(faults), (
        f"Suspension wrongly rejected: {faults}"
    )


def check_rejects_suspension_resolving_up() -> None:
    """Same shape but the held note resolves UP -- R015: suspensions
    resolve downward by step, no exception."""
    notes: list[Note] = [
        _n(72, Fraction(0), Q * 3, 0),  # C5 held through beat 3
        _n(74, Q * 3, Q, 0),            # resolves UP to D5 -- illegal
        _n(64, Fraction(0), H, 1),
        _n(62, H, Q, 1),                # D4 under held C5: m7
        _n(66, Q * 3, Q, 1),            # F#4 (D5/F#4 = m6, consonant arrival)
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "unprepared_dissonance" in _kinds(faults), (
        f"Upward suspension resolution must be rejected, got {faults}"
    )


def check_accepts_accented_passing_tone() -> None:
    """Upper walks D5-C5-B4 by step; C5 lands on beat 3 over D4 (m7)
    approached and left by step -- legal accented passing tone."""
    notes: list[Note] = [
        _n(74, Fraction(0), H, 0),   # D5 over D4: octave... use F4 below
        _n(72, H, Q, 0),             # C5 on beat 3
        _n(71, Q * 3, Q, 0),         # B4
        _n(66, Fraction(0), H, 1),   # F#4 (D5/F#4 m6)
        _n(62, H, H, 1),             # D4 under C5: m7 dissonant; C5 by step both ways
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "unprepared_dissonance" not in _kinds(faults), (
        f"Accented passing tone wrongly rejected: {faults}"
    )


def check_accepts_sub_sixteenth_figuration_on_strong_beat() -> None:
    """A DEMISEMIQUAVER (1/32) clashing on a strong beat is melodic figuration, not a
    structural vertical, and must NOT be flagged (figuration gate). The weight floor
    dropped to a semiquaver (operator ruling 2026-08-19), so only a 1/32 is now spared;
    the sibling below pins that the same shape with a 1/16 now FLAGS.

    Upper LEAPS into G4 on beat 3 and leaps away to B4 -- so the accented-passing
    exemption does NOT apply: only the duration gate can spare it. G4 over the held A3
    is a m7.
    """
    notes: list[Note] = [
        _n(72, Fraction(0), H, 0),       # C5 over A3: m3, fine on beat 1
        _n(67, H, T, 0),                 # G4 demisemiquaver on beat 3, leapt into
        _n(71, H + T, H - T, 0),         # leaps away to B4, fills the bar
        _n(57, Fraction(0), Q * 3, 1),   # A3 held under beat 3: G4/A3 = m7
        _n(60, Q * 3, Q, 1),             # C4
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "unprepared_dissonance" not in _kinds(faults), (
        f"Sub-sixteenth figuration wrongly flagged as a vertical: {faults}"
    )


def check_flags_sixteenth_dissonance_on_strong_beat() -> None:
    """The same shape but the clashing note is a SEMIQUAVER (1/16): under the new floor a
    1/16 is weighty, so the leapt-into strong-beat m7 IS flagged (operator ruling
    2026-08-19 -- the audible clashes the old 1/8 floor let pass)."""
    notes: list[Note] = [
        _n(72, Fraction(0), H, 0),
        _n(67, H, S, 0),                 # G4 SEMIQUAVER on beat 3, leapt into
        _n(71, H + S, H - S, 0),
        _n(57, Fraction(0), Q * 3, 1),   # A3 held: G4/A3 = m7 on the strong beat
        _n(60, Q * 3, Q, 1),
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "unprepared_dissonance" in _kinds(faults), (
        f"A weighty 1/16 strong-beat dissonance was not flagged: {faults}"
    )


# ---------------------------------------------------------------------------
# Exposed weak-beat second (#0062)
# ---------------------------------------------------------------------------


def check_rejects_exposed_weak_beat_second() -> None:
    """A literal vertical 2nd on a WEAK beat where a voice is leap-isolated
    (the bar-17 repro shape): upper voice leaps in and is terminal, forming a
    minor 2nd with the lower voice on beat 4. The strong-beat dissonance check
    never sees it (beat 4 is weak), so only `exposed_second` should fire."""
    notes: list[Note] = [
        _n(72, Fraction(0), H, 0),       # C5 over E4: m6 on beat 1
        _n(76, H, Q, 0),                 # E5 over G4: M6 on beat 3
        _n(60, Q * 3, Q, 0),             # C4 on beat 4: leapt into (E5->C4), terminal
        _n(64, Fraction(0), H, 1),       # E4
        _n(67, H, Q, 1),                 # G4 on beat 3
        _n(59, Q * 3, Q, 1),             # B3 on beat 4: C4/B3 = minor 2nd
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "exposed_second" in _kinds(faults), (
        f"Exposed leap-isolated weak-beat 2nd must be flagged, got {faults}"
    )
    assert "voice_crossing" not in _kinds(faults), (
        f"Upper stayed above the lower; no crossing expected: {faults}"
    )


def check_accepts_neighbour_tone_weak_second() -> None:
    """A weak-beat 2nd where the dissonant voice is a NEIGHBOUR (step in, step
    out) is idiomatic figuration and must NOT be flagged: a lower neighbour
    B4 (C5->B4->C5) over a sustained A4 makes a major 2nd on beat 2, but B4 is
    approached and left by step, so no voice is leap-isolated."""
    notes: list[Note] = [
        _n(72, Fraction(0), Q, 0),       # C5
        _n(71, Q, Q, 0),                 # B4 (lower neighbour) on beat 2: B4/A4 = M2
        _n(72, H, Q, 0),                 # C5 (step back)
        _n(72, Q * 3, Q, 0),             # C5
        _n(69, Fraction(0), H, 1),       # A4 sustained under beats 1-2
        _n(64, H, H, 1),                 # E4 under beats 3-4 (C5/E4 = m6)
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "exposed_second" not in _kinds(faults), (
        f"Neighbour-tone weak-beat 2nd wrongly flagged: {faults}"
    )


def check_strong_beat_second_is_not_an_exposed_second() -> None:
    """The exposed_second guard is the WEAK-beat complement of the strong-beat
    dissonance check -- they must never double-flag. A leap-isolated 2nd on a
    STRONG beat is an unprepared_dissonance, not an exposed_second."""
    notes: list[Note] = [
        _n(72, Fraction(0), H, 0),       # C5 over E4: m6 on beat 1
        _n(60, H, Q, 0),                 # C4 on beat 3 (strong): leapt into, leaps away
        _n(72, Q * 3, Q, 0),             # C5 (leaps away)
        _n(64, Fraction(0), H, 1),       # E4
        _n(59, H, H, 1),                 # B3 under beat 3: C4/B3 = minor 2nd
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    kinds: set[str] = _kinds(faults)
    assert "unprepared_dissonance" in kinds, (
        f"Strong-beat leap-isolated 2nd must be an unprepared_dissonance: {faults}"
    )
    assert "exposed_second" not in kinds, (
        f"A strong-beat 2nd must not also be flagged exposed_second: {faults}"
    )


def check_sub_sixteenth_exposed_second_is_figuration_not_flagged() -> None:
    """The figuration duration gate applies on weak beats too: a leap-isolated 2nd whose
    member is briefer than the SEMIQUAVER floor (a 1/32) is melodic figuration brushing the
    beat, not a structural vertical, and must NOT be flagged (weight floor 1/16, operator
    ruling 2026-08-19)."""
    notes: list[Note] = [
        _n(72, Fraction(0), H, 0),       # C5 over E4
        _n(76, H, Q, 0),                 # E5 on beat 3
        _n(60, Q * 3, T, 0),             # C4 demisemiquaver on beat 4: leapt into
        _n(79, Q * 3 + T, Q - T, 0),     # G5 (leaps away), fills the bar
        _n(64, Fraction(0), H, 1),       # E4
        _n(67, H, Q, 1),                 # G4
        _n(59, Q * 3, Q, 1),             # B3: C4(1/32)/B3 = m2 but C4 sub-sixteenth
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "exposed_second" not in _kinds(faults), (
        f"Sub-sixteenth figuration wrongly flagged as an exposed second: {faults}"
    )


# ---------------------------------------------------------------------------
# Mutation: range and spacing
# ---------------------------------------------------------------------------


def check_rejects_out_of_range_pitch() -> None:
    notes: list[Note] = _clean_bar() + [_n(96, Fraction(1), Q, 0)]  # C7 > 89
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "range" in _kinds(faults), f"Expected range fault, got {faults}"


def check_wide_spacing_is_not_a_fault() -> None:
    """The spacing-ceiling gate was removed 2026-07-11 (Bach's own WTC preludes
    routinely exceed 30 semitones). Voices 32 semitones apart must NOT raise a
    'spacing' fault -- the ear judges wide spacing now, not the checker. This fails
    (re-flagging) if the gate is ever reinstated."""
    notes: list[Note] = [
        _n(84, Fraction(0), Q, 0),   # C6
        _n(83, Q, Q, 0),
        _n(52, Fraction(0), Q, 1),   # E3: 32 semitones below C6
        _n(53, Q, Q, 1),
    ]
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "spacing" not in _kinds(faults), f"spacing gate should be gone, got {faults}"


def check_respects_custom_voice_ranges() -> None:
    notes: list[Note] = _clean_bar()
    faults: list[PieceFault] = _check_piece(
        notes=notes,
        metre=METRE,
        voice_ranges={0: (60, 71), 1: (60, 71)},  # C5(72) now out of range
    )
    assert "range" in _kinds(faults), f"Expected range fault under custom range, got {faults}"


# ---------------------------------------------------------------------------
# Mutation: literal repeats (operator ruling 2026-07-11 -- 3 identical in a row = hard)
# ---------------------------------------------------------------------------


def _repeat_bar(base: Fraction) -> list[Note]:
    """One bar of a 3-distinct-pitch figure (C5 E5 G5 E5) at `base` whole notes, voice 0."""
    return [
        _n(72, base, Q, 0), _n(76, base + Q, Q, 0),
        _n(79, base + H, Q, 0), _n(76, base + Q * 3, Q, 0),
    ]


def check_rejects_a_set_of_notes_repeated_identically_three_times() -> None:
    """Operator ruling: the same set of notes played IDENTICALLY 3x in a row is a HARD
    fault. Three byte-identical bars of a 3-pitch figure must raise `literal_repeat`."""
    notes: list[Note] = _repeat_bar(Fraction(0)) + _repeat_bar(Fraction(1)) + _repeat_bar(Fraction(2))
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "literal_repeat" in _kinds(faults), f"Expected literal_repeat, got {faults}"


def check_two_identical_bars_are_not_a_literal_repeat() -> None:
    """Two copies is a restatement (an echo), not a rut -- must NOT fault."""
    notes: list[Note] = _repeat_bar(Fraction(0)) + _repeat_bar(Fraction(1))
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "literal_repeat" not in _kinds(faults), faults


def check_a_reiterated_pedal_pitch_is_not_a_literal_repeat() -> None:
    """A single reiterated pitch (a pedal) has one distinct pitch -- not a 'set of notes'
    -- so it is exempt even under the hard rule (real Bach pedals must pass)."""
    notes: list[Note] = [_n(60, Fraction(i, 4), Q, 0) for i in range(16)]  # 4 bars of C4 quavers
    faults: list[PieceFault] = _check_piece(notes=notes, metre=METRE)
    assert "literal_repeat" not in _kinds(faults), faults


# ---------------------------------------------------------------------------
# Mutation: span boundaries (R016)
# ---------------------------------------------------------------------------


def check_rejects_note_crossing_span_end() -> None:
    notes: list[Note] = _clean_bar() + [
        _n(72, Q * 3, H, 0),  # onset 3/4 + 1/2 crosses the span end at 1
    ]
    # Remove the clean fixture's voice-0 note at 3/4 to avoid overlap.
    notes = [n for n in notes if not (n.voice == 0 and n.onset == Q * 3 and n.duration == Q)]
    faults: list[PieceFault] = _check_piece(
        notes=notes,
        metre=METRE,
        spans=[PieceSpan(name="A", start=Fraction(0), end=Fraction(1))],
    )
    assert "span_boundary" in _kinds(faults), f"Expected R016 fault, got {faults}"


def check_rejects_note_outside_all_spans() -> None:
    notes: list[Note] = _clean_bar() + [_n(72, Fraction(1), Q, 0)]
    faults: list[PieceFault] = _check_piece(
        notes=notes,
        metre=METRE,
        spans=[PieceSpan(name="A", start=Fraction(0), end=Fraction(1))],
    )
    assert "span_boundary" in _kinds(faults), f"Expected R016 drop fault, got {faults}"


def check_accepts_notes_tiling_spans_exactly() -> None:
    notes: list[Note] = _clean_bar() + [
        _n(72, Fraction(1), Q, 0),
        _n(71, Fraction(1) + Q, Q, 0),
        _n(64, Fraction(1), H, 1),
    ]
    faults: list[PieceFault] = _check_piece(
        notes=notes,
        metre=METRE,
        spans=[
            PieceSpan(name="A", start=Fraction(0), end=Fraction(1)),
            PieceSpan(name="B", start=Fraction(1), end=Fraction(2)),
        ],
    )
    assert "span_boundary" not in _kinds(faults), f"Tiled notes rejected: {faults}"


# ---------------------------------------------------------------------------
# unwarranted_chromatic (amended L007/L010, OD-1/B2, v1.2)
# ---------------------------------------------------------------------------


def _slot(start, end, key, function, numeral, chord, raised):
    from common.domain import HarmonicSlot
    return HarmonicSlot(
        start=start, end=end, local_key=key, function=function,
        numeral=numeral, root_pc=sorted(chord)[0],
        chord_pcs=frozenset(chord),
        raised_natural_pcs=frozenset(raised), is_dominant_prep=False,
    )


def _am_grid():
    """Bar 1 = i (T, no raises), bar 2 = functioning V (raised G)."""
    from common.domain import HarmonicGrid
    return HarmonicGrid(slots=(
        _slot(Fraction(0), Fraction(1), "Am", "T", "i",
              {9, 0, 4}, set()),
        _slot(Fraction(1), Fraction(2), "Am", "D", "V",
              {4, 8, 11}, {7}),
    ))


def check_chromatic_clean_under_dominant_slot() -> None:
    """G# over the functioning V and the melodic F# ascending are
    licensed; the natural-minor bar stays clean."""
    notes: list[Note] = [
        _n(69, Fraction(0), H, 0),            # A4 over i
        _n(67, H, H, 0),                      # G natural over i
        _n(66, Fraction(1), Q, 0),            # F#4: melodic 6 under V
        _n(68, Fraction(1) + Q, Q, 0),        # G#4: leading tone under V
        _n(69, Fraction(3, 2), H, 0),         # A4
    ]
    faults = _check_piece(
        notes=notes, metre=METRE, harmonic_grid=_am_grid(),
    )
    assert "unwarranted_chromatic" not in _kinds(faults), [
        f.detail for f in faults if f.kind == "unwarranted_chromatic"
    ]


def check_chromatic_rejected_without_dominant_warrant() -> None:
    """The same G# in the TONIC slot must be rejected (mutation)."""
    notes: list[Note] = [
        _n(68, Fraction(0), H, 0),            # G#4 over i: no warrant
        _n(69, H, H, 0),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE, harmonic_grid=_am_grid(),
    )
    assert "unwarranted_chromatic" in _kinds(faults)


def check_chromatic_rejected_for_nondiatonic_pitch() -> None:
    """A pitch the slot declares no alteration for (Bb over the V of Am) is
    rejected (mutation).

    The old wording -- "not even a raised diatonic" -- repeated the always-true
    inference this checker used to make. Bb's lower neighbour is A, which IS
    diatonic to Am, so Bb reads AS a raised diatonic under that reading, and so
    does every chromatic pc in every key (planner_authority.md S10.3b). It is
    rejected because the slot declares neither a raise of A nor a lowering of B
    -- the actual rule, and the one that still holds now that lowerings are
    warranted."""
    notes: list[Note] = [
        _n(70, Fraction(1), H, 0),            # Bb4 over V: pc 10
        _n(69, Fraction(3, 2), H, 0),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE, harmonic_grid=_am_grid(),
    )
    assert "unwarranted_chromatic" in _kinds(faults)


def check_chromatic_check_skipped_without_grid() -> None:
    """Pre-grid callers (entry gate, old fixtures) see no new faults."""
    notes: list[Note] = [
        _n(68, Fraction(0), H, 0),
        _n(69, H, H, 0),
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    assert "unwarranted_chromatic" not in _kinds(faults)


# --- L010's retrieved-gesture clause (cadence_redesign.md sec 11) -----------


def _dm_retrieved_annotation():
    """The half-bar annotation a 2-bar retrieved PAC gets in D minor (harmonic_planner_cadence
    `_RETRIEVED_HALVES`): iv | V over the first bar, V | i over the second."""
    from common.domain import HarmonicGrid
    return HarmonicGrid(slots=(
        _slot(Fraction(0), H, "Dm", "PD", "iv", {7, 10, 2}, set()),
        _slot(H, Fraction(1), "Dm", "D", "V", {9, 1, 4}, {0}),
        _slot(Fraction(1), Fraction(3, 2), "Dm", "D", "V", {9, 1, 4}, {0}),
        _slot(Fraction(3, 2), Fraction(2), "Dm", "T", "i", {2, 5, 9}, set()),
    ))


def _bwv945_close_in_dm(beat2_bass: int = 49) -> list[Note]:
    """BWV 945's two-voice landing frame transposed to D minor, as duetto Dm/1005 stamps it over its
    last two bars: the bass sounds V6 on beat 2 of the first bar (C#3 at 7/16, approached from A2 and
    leaping to F2 -- no semitone neighbour, so no figural warrant), INSIDE the annotation's iv half.
    *beat2_bass* replaces that C#3."""
    upper: list[tuple[Fraction, Fraction, int]] = [
        (Fraction(0), H, 67), (H, H, 65), (Fraction(1), H, 64), (Fraction(3, 2), H, 62)]
    lower: list[tuple[Fraction, Fraction, int]] = [
        (Fraction(0), E, 43), (E, S, 52), (Fraction(3, 16), S, 50), (Q, S, 49), (Fraction(5, 16), S, 52),
        (Fraction(3, 8), S, 45), (Fraction(7, 16), S, beat2_bass), (H, Fraction(3, 8), 41),
        (Fraction(7, 8), E, 43), (Fraction(1), H, 45), (Fraction(3, 2), H, 38)]
    return ([_n(m, o, d, 0) for o, d, m in upper] + [_n(m, o, d, 1) for o, d, m in lower])


def _chromatic_onsets(faults: list[PieceFault]) -> list[Fraction]:
    return [f.onset for f in faults if f.kind == "unwarranted_chromatic"]


def check_retrieved_span_admits_bachs_own_leading_tone() -> None:
    """MUST ACCEPT: inside a retrieved span, Bach's V6 leading tone in the annotation's iv half keeps
    the gesture's key contract (a minor key's raised 7th is its own tone), so it is not reported."""
    faults = _check_piece(notes=_bwv945_close_in_dm(), metre=METRE,
                          harmonic_grid=_dm_retrieved_annotation(),
                          retrieved_spans=((Fraction(0), Fraction(2)),))
    assert _chromatic_onsets(faults) == [], [f.detail for f in faults if f.kind == "unwarranted_chromatic"]


def check_same_leading_tone_outside_a_retrieved_span_is_rejected() -> None:
    """MUST REJECT (the clause's twin): the same notes NOT owned by a retrieved final are generated
    notes, held to the grid alone -- the C#3 at 7/16 has no warrant in the iv slot. The C#3 at 1/4
    steps to D3 and stays figurally licit, so exactly one fault."""
    faults = _check_piece(notes=_bwv945_close_in_dm(), metre=METRE,
                          harmonic_grid=_dm_retrieved_annotation())
    assert _chromatic_onsets(faults) == [Fraction(7, 16)], [f.detail for f in faults]


def check_retrieved_span_still_rejects_a_tone_outside_the_key_contract() -> None:
    """MUST REJECT inside the span: D#3 (the lowered 2nd of D minor, a tone of none of its scale forms)
    leaping to F2 keeps no key contract -- what a gesture transposed into the wrong key sounds -- so the
    clause admits nothing and the fault stands."""
    faults = _check_piece(notes=_bwv945_close_in_dm(beat2_bass=51), metre=METRE,
                          harmonic_grid=_dm_retrieved_annotation(),
                          retrieved_spans=((Fraction(0), Fraction(2)),))
    assert _chromatic_onsets(faults) == [Fraction(7, 16)], [f.detail for f in faults]


# ---------------------------------------------------------------------------
# D012 severity tiers + R015 pedal exemption (v1_3_plan item 10)
# ---------------------------------------------------------------------------


def _clash_bar(onset0: Fraction) -> list[Note]:
    """A strong-beat fourth (F4 over C4) leapt to and from in both
    voices -- unprepared dissonance wherever it stands."""
    return [
        _n(65, onset0, Q, 0),          # F4 on the strong beat, by leap
        _n(57, onset0 + Q, Q, 0),      # leaps away
        _n(60, onset0, Q, 1),          # C4 below
        _n(52, onset0 + Q, Q, 1),
    ]


def check_dissonance_severity_is_cadence_scoped() -> None:
    notes: list[Note] = _clash_bar(onset0=Fraction(0))
    in_cadence = _check_piece(
        notes=notes, metre=METRE,
        spans=[PieceSpan(name="cadence@1", start=Fraction(0),
                               end=Fraction(1))],
    )
    in_episode = _check_piece(
        notes=notes, metre=METRE,
        spans=[PieceSpan(name="episode@1", start=Fraction(0),
                               end=Fraction(1))],
    )
    cad = [f for f in in_cadence if f.kind == "unprepared_dissonance"]
    epi = [f for f in in_episode if f.kind == "unprepared_dissonance"]
    assert cad and all(f.severity == "error" for f in cad)
    # Off-cadence on a span-carrying surface, unprepared_dissonance is DROPPED entirely --
    # idiomatic two-voice writing, not warned (operator ruling 2026-08-24).
    assert not epi, epi


def check_relaxed_kinds_carry_warning_severity() -> None:
    """parallel_perfect / voice_crossing / voice_unison were demoted from PIECE_ERROR_KINDS to
    warnings (operator ruling 2026-08-28, docs/Tier3_Design/checker_bach_calibration.md): the corpus
    shows Bach does all three in two voices, so they inform and steer but never gate an audition. The
    parallel is still DETECTED here -- only its severity dropped from error to warning. (The
    generation gate stays strict on parallels, TWO_VOICE_HARD_ERROR_KINDS -- a separate, local set.)"""
    notes: list[Note] = [
        _n(72, Fraction(0), Q, 0), _n(74, Q, Q, 0),   # parallel fifths
        _n(65, Fraction(0), Q, 1), _n(67, Q, Q, 1),
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    par = [f for f in faults if f.kind == "parallel_perfect"]
    assert par and all(f.severity == "warning" for f in par)


def check_masked_and_exposed_are_cadence_scoped_at_piece_but_hard_at_gates() -> None:
    """Operator ruling 2026-08-23: masked_resolution and exposed_second_over_sustain are
    cadence-scoped at the PIECE audition level (out of PIECE_ERROR_KINDS, tiered by cadence
    window like unprepared_dissonance) but stay hard UNCONDITIONALLY at the context-free
    two-voice subject/seat gates. The whole tiering invariant, falsifiable on any single
    membership flip -- the coupling the ruling insists on getting right."""
    from common.constants import (
        PAIR_GATE_HARD_KINDS,
        PIECE_CADENCE_SCOPED_KINDS,
        PIECE_ERROR_KINDS,
        TWO_VOICE_HARD_ERROR_KINDS,
    )
    for kind in ("masked_resolution", "exposed_second_over_sustain"):
        assert kind not in PIECE_ERROR_KINDS, kind
        assert kind in PIECE_CADENCE_SCOPED_KINDS, kind
        assert kind in TWO_VOICE_HARD_ERROR_KINDS, kind
        assert kind in PAIR_GATE_HARD_KINDS, kind


def check_pedal_point_exempts_dissonance_above_it() -> None:
    """A fourth over a re-struck full-bar pedal is the cadential 6/4
    idiom, not a fault (R015 as amended)."""
    notes: list[Note] = [
        _n(65, Fraction(0), Q, 0),     # F4 by leap over the pedal
        _n(57, Q, Q, 0),
        _n(72, H, H, 0),
        _n(48, Fraction(0), H, 1),     # C3 pedal: two half-bar strikes
        _n(48, H, H, 1),
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    assert "unprepared_dissonance" not in _kinds(faults), [
        f.detail for f in faults
    ]


def check_short_bass_note_is_no_pedal() -> None:
    """Mutation: the same fourth over a HALF-bar bass is still flagged."""
    notes: list[Note] = [
        _n(65, Fraction(0), Q, 0),
        _n(57, Q, Q, 0),
        _n(48, Fraction(0), H, 1),     # only half a bar: not a pedal
        _n(50, H, H, 1),
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    assert "unprepared_dissonance" in _kinds(faults)


# ---------------------------------------------------------------------------
# cross_relation + voice_crossing (v1_3_plan items 6-7)
# ---------------------------------------------------------------------------


def check_cross_relation_detected_inside_one_slot() -> None:
    """G# in one voice against G natural in the other within the same
    V-of-Am slot: the false-relation class (mutation fixture; the
    spell_lines coordination prevents these in generated output)."""
    notes: list[Note] = [
        _n(68, Fraction(1), Q, 0),     # G#4 over the V slot
        _n(69, Fraction(1) + Q, Q, 0),
        _n(55, Fraction(1), H, 1),     # G3 natural, same slot
    ]
    faults = _check_piece(
        notes=notes, metre=METRE, harmonic_grid=_am_grid(),
    )
    assert "cross_relation" in _kinds(faults)
    cr = [f for f in faults if f.kind == "cross_relation"]
    assert all(f.severity == "warning" for f in cr)


def check_cross_relation_detected_with_the_raise_in_the_lower_voice() -> None:
    """The same G# against G natural, the raise now in voice 1 BELOW the natural in voice 0.
    The test used to read only the lower-index voice's raises, so this passed silently."""
    notes: list[Note] = [
        _n(67, Fraction(1), H, 0),     # G4 natural above
        _n(56, Fraction(1), Q, 1),     # G#3 below, same V slot
        _n(57, Fraction(1) + Q, Q, 1),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE, harmonic_grid=_am_grid(),
    )
    assert "cross_relation" in _kinds(faults), [f.detail for f in faults]


def check_cross_relation_detected_on_the_melodic_minor_sixth() -> None:
    """F# (the melodic-minor 6th, licit under the V that raises G) against F natural in the other
    voice of the same slot. The warrant licensed the F# while the false-relation test read only
    the slot's declared raises, so the rub blind Bob heard in the D-minor inventions went
    unreported (2026-09-16)."""
    notes: list[Note] = [
        _n(66, Fraction(1), Q, 0),     # F#4: melodic 6 under V
        _n(68, Fraction(1) + Q, Q, 0), # G#4
        _n(53, Fraction(1), H, 1),     # F3 natural, same slot
    ]
    faults = _check_piece(
        notes=notes, metre=METRE, harmonic_grid=_am_grid(),
    )
    assert "cross_relation" in _kinds(faults), [f.detail for f in faults]
    assert "unwarranted_chromatic" not in _kinds(faults), [f.detail for f in faults]


def check_no_cross_relation_on_the_melodic_sixth_without_its_natural() -> None:
    """The same melodic F# against E, with no F natural anywhere, stays silent."""
    notes: list[Note] = [
        _n(66, Fraction(1), Q, 0),     # F#4
        _n(68, Fraction(1) + Q, Q, 0), # G#4
        _n(52, Fraction(1), H, 1),     # E3
    ]
    faults = _check_piece(
        notes=notes, metre=METRE, harmonic_grid=_am_grid(),
    )
    assert "cross_relation" not in _kinds(faults), [f.detail for f in faults]


def check_no_cross_relation_when_voices_agree() -> None:
    notes: list[Note] = [
        _n(68, Fraction(1), Q, 0),     # G#4
        _n(69, Fraction(1) + Q, Q, 0),
        _n(64, Fraction(1), H, 1),     # E3: chord tone, no G natural
    ]
    faults = _check_piece(
        notes=notes, metre=METRE, harmonic_grid=_am_grid(),
    )
    assert "cross_relation" not in _kinds(faults)


def check_persistent_crossing_flagged() -> None:
    """Voice 0 a third BELOW voice 1 for a whole bar (#0015). Still DETECTED, but a WARNING at the
    piece level since the operator ruling 2026-08-28 (was error 2026-08-22 -> 2026-08-28): the
    corpus shows Bach's two-part inventions cross hands routinely (checker_bach_calibration.md), so
    crossing informs and steers but no longer gates the audition."""
    notes: list[Note] = [
        _n(60, Fraction(0), H, 0), _n(62, H, H, 0),      # C4 D4
        _n(64, Fraction(0), H, 1), _n(65, H, H, 1),      # E4 F4 above
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    assert "voice_crossing" in _kinds(faults)
    vc = [f for f in faults if f.kind == "voice_crossing"]
    assert all(f.severity == "warning" for f in vc), (
        f"unplanned crossing is a WARNING at the piece level (ruling 2026-08-28): {vc}"
    )


def check_momentary_crossing_flagged() -> None:
    """A SINGLE crotchet of crossing still FLAGS (VOICE_CROSSING_MIN_BAR_FRACTION = 0, no duration
    excuse), but at WARNING severity since the operator ruling 2026-08-28 (was error 2026-08-22):
    Bach crosses hands freely in two-part writing (checker_bach_calibration.md), so a crossing
    informs and steers but no longer gates the audition."""
    notes: list[Note] = [
        _n(60, Fraction(0), Q, 0), _n(72, Q, Q * 3, 0),  # C4 (below) then C5 (above)
        _n(64, Fraction(0), Q, 1), _n(60, Q, Q * 3, 1),  # E4 above C4 for one crotchet
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    assert "voice_crossing" in _kinds(faults), (
        f"a single crotchet of crossing must still flag (VOICE_CROSSING_MIN_BAR_FRACTION=0): {faults}"
    )
    vc = [f for f in faults if f.kind == "voice_crossing"]
    assert all(f.severity == "warning" for f in vc), vc


def check_momentary_crossing_in_exempt_span_silent() -> None:
    """The SAME one-crotchet crossing as check_momentary_crossing_flagged, inside a
    crossing_exempt (PLANNED, L004 invertible) span, must stay SILENT -- the ruling
    forbids UNPLANNED crossing, not planned invertible counterpoint. Falsifiable
    contrast: identical notes, only the exempt span differs, and it flips the verdict."""
    notes: list[Note] = [
        _n(60, Fraction(0), Q, 0), _n(72, Q, Q * 3, 0),
        _n(64, Fraction(0), Q, 1), _n(60, Q, Q * 3, 1),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        spans=[PieceSpan(
            name="entry@1", start=Fraction(0), end=Fraction(1),
            crossing_exempt=True,
        )],
    )
    assert "voice_crossing" not in _kinds(faults), (
        f"a planned (exempt) crossing must stay silent: {faults}"
    )


def check_crossing_exempt_span_stays_silent() -> None:
    """An inverted-register entry (lead in the lower voice) is
    intentional invertible counterpoint (L004)."""
    notes: list[Note] = [
        _n(60, Fraction(0), H, 0), _n(62, H, H, 0),
        _n(64, Fraction(0), H, 1), _n(65, H, H, 1),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        spans=[PieceSpan(
            name="entry@1", start=Fraction(0), end=Fraction(1),
            crossing_exempt=True,
        )],
    )
    assert "voice_crossing" not in _kinds(faults)


def check_exempt_pairs_excuses_only_the_named_pair() -> None:
    """#0356: a span may name WHICH pairs its exemption covers. The accompanied canon's
    strict images are each other's invertible image, so their crossing is planned; its free
    bass is COMPOSED against them, so a crossing between the bass and a strict voice is not.
    Three voices on one keyboard, voices 0 and 1 crossing AND voice 0 crossing voice 2: the
    span declares only (0, 1), so exactly one of the two must survive."""
    notes: list[Note] = [
        _n(60, Fraction(0), H, 0), _n(60, H, H, 0),      # C4 -- under both others
        _n(64, Fraction(0), H, 1), _n(65, H, H, 1),      # E4 F4 above voice 0
        _n(67, Fraction(0), H, 2), _n(69, H, H, 2),      # G4 A4 above voice 0
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        pairs=_on("keyboard_3_rh"), voice_ranges=_COMPASS,
        spans=[PieceSpan(
            name="figuration@1", start=Fraction(0), end=Fraction(1),
            crossing_exempt=True, exempt_pairs=frozenset({(0, 1)}),
        )],
    )
    crossed: set[tuple[int, ...]] = {
        f.voices for f in faults if f.kind == "voice_crossing"}
    assert (0, 2) in crossed, (
        f"the UNDECLARED pair (0, 2) -- the composed bass against a strict voice -- must "
        f"still be flagged; a pair-scoped exemption that swallows it is the bug #0356 "
        f"warns against: {faults}"
    )
    assert (0, 1) not in crossed, (
        f"the DECLARED pair (0, 1) must be silent: {faults}"
    )


def check_exempt_pairs_none_still_excuses_every_pair() -> None:
    """#0356's compatibility half: `exempt_pairs=None` -- the default, and what
    `driver_spans` stamps on an imitative ENTRY span -- exempts every pair, because an
    entry is the whole texture rearranging itself. Falsifiable contrast with
    check_exempt_pairs_excuses_only_the_named_pair: the SAME three-voice geometry, the only
    difference being the absent pair set, and now BOTH crossings go silent."""
    notes: list[Note] = [
        _n(60, Fraction(0), H, 0), _n(60, H, H, 0),
        _n(64, Fraction(0), H, 1), _n(65, H, H, 1),
        _n(67, Fraction(0), H, 2), _n(69, H, H, 2),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        pairs=_on("keyboard_3_rh"), voice_ranges=_COMPASS,
        spans=[PieceSpan(
            name="entry@1", start=Fraction(0), end=Fraction(1), crossing_exempt=True,
        )],
    )
    assert "voice_crossing" not in _kinds(faults), (
        f"an unqualified crossing_exempt span must excuse every pair: {faults}"
    )


def check_persistent_crossing_on_shared_body_still_flagged() -> None:
    """#0103: the SAME persistent crossing as check_persistent_crossing_flagged,
    but with both voices declared on one physical body (a keyboard's two hands).
    Crossing loses hand identity (#0015) -- the rule must still fire, so the
    topology scoping does not gut the keyboard case."""
    notes: list[Note] = [
        _n(60, Fraction(0), H, 0), _n(62, H, H, 0),      # C4 D4
        _n(64, Fraction(0), H, 1), _n(65, H, H, 1),      # E4 F4 above
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        pairs=_on("keyboard_2"), voice_ranges=_COMPASS,
    )
    assert "voice_crossing" in _kinds(faults), (
        f"shared-body persistent crossing must still be flagged: {faults}"
    )


def check_persistent_crossing_on_distinct_bodies_silent() -> None:
    """#0103 (FD-12): the SAME geometry that fires on a keyboard must be SILENT
    on a consort. The two voices ride distinct physical bodies (recorder alto
    vs tenor), where register inversion is idiomatic counterpoint, not a lost
    hand identity. Falsifiable contrast: identical notes to
    check_persistent_crossing_flagged (which fires with no topology) -- only the
    body topology differs, and it flips the verdict to silent."""
    notes: list[Note] = [
        _n(60, Fraction(0), H, 0), _n(62, H, H, 0),      # C4 D4
        _n(64, Fraction(0), H, 1), _n(65, H, H, 1),      # E4 F4 above
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        pairs=_on("duo_2"), voice_ranges=_COMPASS,
    )
    assert "voice_crossing" not in _kinds(faults), (
        f"distinct-body (consort) crossing must be silent (#0103): {faults}"
    )


# ---------------------------------------------------------------------------
# voice_unison -- the two-voice collapse (#0325)
# ---------------------------------------------------------------------------


def check_unison_collapse_flagged() -> None:
    """#0325: two INDEPENDENT voices land on the exact same pitch (G4) and hold it -- the two-voice
    frame folds into one audible line. Still DETECTED, but a WARNING by parity with voice_crossing
    since the operator ruling 2026-08-28 (was error): Bach touches unison in two-part writing
    (checker_bach_calibration.md), so it informs and steers but no longer gates the audition."""
    notes: list[Note] = [
        _n(67, Fraction(0), Fraction(1), 0),   # G4, whole bar, voice 0
        _n(67, Fraction(0), Fraction(1), 1),   # G4, whole bar, voice 1 -- a bare unison
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    assert "voice_unison" in _kinds(faults), (
        f"a sustained unison between two voices must flag (#0325): {faults}"
    )
    vu = [f for f in faults if f.kind == "voice_unison"]
    assert all(f.severity == "warning" for f in vu), (
        f"a unison collapse is a WARNING at the piece level (ruling 2026-08-28): {vu}"
    )


def check_a_third_apart_is_not_a_unison() -> None:
    """Falsifiable control: the SAME geometry a semitone... a THIRD apart is two
    distinct pitches, not a collapse. Only exact equality fires."""
    notes: list[Note] = [
        _n(67, Fraction(0), Fraction(1), 0),   # G4
        _n(64, Fraction(0), Fraction(1), 1),   # E4 -- a third below, not a unison
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    assert "voice_unison" not in _kinds(faults), (
        f"a third is not a unison collapse: {faults}"
    )


def check_octave_is_not_a_unison() -> None:
    """An OCTAVE (12 semitones) is two distinct pitches, not one folded line, so it
    is not a unison collapse (`==` is exact, not pitch-class). Falsifiable: a check
    that compared pitch classes would wrongly fire here."""
    notes: list[Note] = [
        _n(79, Fraction(0), Fraction(1), 0),   # G5
        _n(67, Fraction(0), Fraction(1), 1),   # G4 -- an octave below, not a unison
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    assert "voice_unison" not in _kinds(faults), (
        f"an octave is not a unison collapse: {faults}"
    )


def check_unison_in_exempt_span_silent() -> None:
    """The SAME bare unison as check_unison_collapse_flagged, inside a crossing_exempt
    (PLANNED, L004 invertible) span, stays SILENT -- the unison detector reuses the
    crossing check's exemption. Falsifiable contrast: identical notes, only the exempt
    span differs, and it flips the verdict."""
    notes: list[Note] = [
        _n(67, Fraction(0), Fraction(1), 0),
        _n(67, Fraction(0), Fraction(1), 1),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        spans=[PieceSpan(
            name="entry@1", start=Fraction(0), end=Fraction(1),
            crossing_exempt=True,
        )],
    )
    assert "voice_unison" not in _kinds(faults), (
        f"a planned (exempt) unison must stay silent: {faults}"
    )


def check_unison_in_cadence_span_silent() -> None:
    """A cadential unison is idiomatic, not a collapse: two voices converging on the
    tonic at a cadence (the species rule permits a unison on the final note). The
    unison detector EXEMPTS a cadence span (`name` starts with `cadence`), unlike the
    crossing check. Falsifiable contrast: the SAME bare unison as
    check_unison_collapse_flagged, only the cadence span differs, and it flips the
    verdict to silent -- the fix for the PAC-renderer false positive (#0325)."""
    notes: list[Note] = [
        _n(67, Fraction(0), Fraction(1), 0),
        _n(67, Fraction(0), Fraction(1), 1),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        spans=[PieceSpan(name="cadence@1", start=Fraction(0), end=Fraction(1))],
    )
    assert "voice_unison" not in _kinds(faults), (
        f"a cadential unison must stay silent (#0325): {faults}"
    )


def check_mid_phrase_unison_outside_cadence_still_flagged() -> None:
    """The cadence exemption must NOT gut the mid-phrase case: the SAME unison in a
    NON-cadence span still fires (the duetto's collapses are mid-flow, not cadential).
    Falsifiable contrast to check_unison_in_cadence_span_silent: only the span name
    differs (`entry` vs `cadence`), and it flips the verdict back to flagged."""
    notes: list[Note] = [
        _n(67, Fraction(0), Fraction(1), 0),
        _n(67, Fraction(0), Fraction(1), 1),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        spans=[PieceSpan(name="entry@1", start=Fraction(0), end=Fraction(1))],
    )
    assert "voice_unison" in _kinds(faults), (
        f"a mid-phrase unison in a non-cadence span must still flag (#0325): {faults}"
    )


def check_unison_on_distinct_bodies_silent() -> None:
    """#0103: the SAME unison that fires on a keyboard is SILENT on a consort. Two
    voices on distinct physical bodies (recorder alto vs tenor) each ride their own
    instrument; a momentary same-pitch coincidence there is not a shared-body texture
    collapse. Falsifiable contrast: only the body topology differs from
    check_unison_collapse_flagged, and it flips the verdict to silent."""
    notes: list[Note] = [
        _n(67, Fraction(0), Fraction(1), 0),
        _n(67, Fraction(0), Fraction(1), 1),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        pairs=_on("duo_2"), voice_ranges=_COMPASS,
    )
    assert "voice_unison" not in _kinds(faults), (
        f"distinct-body (consort) unison must be silent (#0103): {faults}"
    )


def check_unison_on_shared_body_flagged() -> None:
    """#0103: the same unison with both voices on ONE body (a keyboard's two hands)
    still fires -- the shared-body scoping does not gut the keyboard case (the duetto,
    which surfaced #0325, is a harpsichord)."""
    notes: list[Note] = [
        _n(67, Fraction(0), Fraction(1), 0),
        _n(67, Fraction(0), Fraction(1), 1),
    ]
    faults = _check_piece(
        notes=notes, metre=METRE,
        pairs=_on("keyboard_2"), voice_ranges=_COMPASS,
    )
    assert "voice_unison" in _kinds(faults), (
        f"shared-body unison must still be flagged: {faults}"
    )


