# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The invertibility PROFILE of a solved pair -- the single source of truth.

Invertibility at interval N is a property of the realised S+CS verticals (voice 0
vs voice 1), transposition-invariant (design S5, settled 2026-08-19). This measures
it directly, per interval, on the SOLVED pair's fixed pitches: for each distance the
countersubject is lifted a genuine voice-exchange above the subject (distance plus
whole octaves) and the derivative combination is realised through the SAME realiser
the pair gate uses (theory.harmony.realise_statement_voices) and judged by the SAME
authority (checker.piece_checker.check_piece). Direct realisation, not the mod-7
proxy, because the proxy is wrong in both directions -- it cannot see a DERIVED
parallel (parallel thirds invert to octaves at the tenth) and over-rejects a TREATED
variable interval (a suspended sixth whose twelfth-derivative seventh resolves down).

This is the ONE measurement: `pair_export` stamps its result onto
GeneratedSubjectPair.invertible_at / inversion_shifts, and the DCP layer READS that
profile off the pair rather than re-certifying it. The invertibility MODES in
`invertibility.py` remain, as constraints for when a solve WANTS to force a
capability; the library's organising unit is this measured profile, not the mode.

Key is immaterial (transposition-invariant), so a pair is certified in its own
canonical `home_key` alone -- one representative per mode is exact.
"""
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import permutations

from common.constants_piece import FULL_MIDI_RANGE, PAIR_GATE_HARD_KINDS
from counterpoint.false_relation import leading_note_relations, simultaneous_false_relations
from common.domain import GeneratedSubjectPair
from theory.stack_seat import seat_triple
from theory.metre import beat_length

# The three inversion distances of classical double counterpoint, in diatonic
# STEPS: octave, tenth, twelfth. The engine counts distance in steps (7/9/11);
# the pair/manifest report the interval NAME (8/10/12 = steps + 1, counted
# inclusively). This module is the single source of both.
DCP_DISTANCES: tuple[int, ...] = (7, 9, 11)
INTERVAL_NUMBER: dict[int, int] = {7: 8, 9: 10, 11: 12}

# The hard faults an inversion is judged on: the shared DCP pair gate (PAIR_GATE_HARD_KINDS)
# -- the two-voice piece error standard PLUS the unconditional unprepared_dissonance
# invertibility needs. Aligned to the piece standard (2026-08-21, was the narrow parallels +
# unprepared pair) so an exposed 2nd over a sustain is caught here too, and shared with
# subject_dcp_statement_gate via common (no longer hand-copied: the constant lives in common,
# which counterpoint already imports, design S8).

# Realisation anchors for the synthetic derivative (subject lower, CS lifted above
# it). Seated LOW (subject octave 3, CS octave 2) so the CS -- lifted up to ~2.5
# octaves -- stays under the MIDI-127 realiser assert; only the anchor DIFFERENCE
# reaches exchange_shift, so the seat is verdict-neutral (classes are register-
# invariant). The derivative is an abstract combination, not a line, so both voices
# are declared unbounded to suppress spurious range faults (not a DCP fault kind).
_SUBJECT_ANCHOR_OCT: int = 3
_CS_ANCHOR_OCT: int = 2
_UNBOUNDED_RANGE: dict[int, tuple[int, int]] = dict.fromkeys((0, 1), FULL_MIDI_RANGE)


@dataclass(frozen=True)
class InvertibilityProfile:
    """The measured capability of one pair: the certified inversion INTERVALS
    (8/10/12) and, per certified interval, the diatonic exchange shift that seats
    the CS above the subject to realise the voice exchange. Octave-invertibility
    is one measured capability among three, never a requirement (settled
    2026-08-19); a pair may be tenth+twelfth-invertible and not octave-invertible."""
    distances: tuple[int, ...]            # interval numbers, ascending
    shift_by_distance: dict[int, int]     # interval number -> diatonic exchange shift


def _line_positions(*, degrees: list[int], pitch_levels: list[int], anchor_oct: int) -> list[int]:
    """Absolute diatonic positions exactly as realise_statement_voices seats them:
    base = anchor*7 + (degrees[0]-1), then the voice's own contour."""
    base: int = anchor_oct * 7 + (degrees[0] - 1)
    return [base + pl - pitch_levels[0] for pl in pitch_levels]


def exchange_shift(
    *, subject_degrees: list[int], subject_pitch_levels: list[int],
    cs_degrees: list[int], cs_pitch_levels: list[int], distance: int,
) -> int:
    """The diatonic shift (distance + whole octaves) that places the CS strictly
    above the subject everywhere, so the derivative is a genuine voice exchange
    with derived classes (distance - m) mod 7."""
    assert distance in DCP_DISTANCES, (
        f"distance must be one of {DCP_DISTANCES} (diatonic steps), got {distance}"
    )
    subj_pos: list[int] = _line_positions(
        degrees=subject_degrees, pitch_levels=subject_pitch_levels, anchor_oct=_SUBJECT_ANCHOR_OCT)
    cs_pos: list[int] = _line_positions(
        degrees=cs_degrees, pitch_levels=cs_pitch_levels, anchor_oct=_CS_ANCHOR_OCT)
    clearance: int = max(subj_pos) - min(cs_pos) + 1
    deficit: int = clearance - distance
    octaves_up: int = (deficit + 6) // 7 if deficit > 0 else 0
    return distance + 7 * octaves_up


def _derived_faults(*, pair: GeneratedSubjectPair, distance: int, shift: int) -> list:
    """Hard faults (parallel perfects, unprepared dissonances) in the derivative
    combination at *distance*, realised and judged by the pair gate's authorities
    in the pair's own canonical key (invertibility is transposition-invariant).

    Chromatic alterations (the solver's raised leading tone, +1 on a minor degree 7) are
    realised so the certification judges what SOUNDS, not the natural minor the scale spells.
    The unshifted SUBJECT always keeps its own alteration. The shifted CS keeps its alteration
    ONLY at the OCTAVE inversion (shift a whole octave, `shift % 7 == 0`, so its degrees are
    unchanged): at the tenth and twelfth the shift moves every CS degree, and a raised leading
    tone moved to another degree is no longer a leading tone, so the shifted CS's alteration is
    dropped. A pair with no alteration (majors, the 1-bar frames) realises byte-identically. A letter sounded in
    two spellings at once is NOT judged here (#0463): a derivative is a restatement, which the piece
    spells from its grid, one mode per slot, and dropping the shifted alteration would invent clashes that
    never sound. The statement gate and `answer_profile` judge it where the stored spellings sound. A raised leading
    note against its natural within a beat (M3c.3 (A), `false_relation.leading_note_relations`) IS judged here: the
    development entries restate the stored spelling, so a distance whose pairing sounds it is not deployed."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    notes = derived_notes(pair=pair, shift=shift)
    return [f for f in check_piece(notes=notes, metre=pair.metre, voice_ranges=_UNBOUNDED_RANGE,
                                   pairs=PAIR_DEFAULT)
            if f.kind in PAIR_GATE_HARD_KINDS] + leading_note_relations(notes, beat_length(metre=pair.metre))


def derived_notes(*, pair: GeneratedSubjectPair, shift: int) -> list:
    """The derivative combination's notes -- the countersubject raised by *shift* diatonic steps above the subject,
    in the pair's own key (`_derived_faults`' docstring says which alteration each line keeps). One home of the
    realisation the invertibility certifier and the library's class count (`subject_dcp_class`) both read."""
    from theory.harmony import realise_statement_voices
    cs_degrees: list[int] = list(pair.cs1_degrees)
    base: int = _CS_ANCHOR_OCT * 7 + (cs_degrees[0] - 1) + shift
    shifted_degrees: list[int] = [((d - 1 + shift) % 7) + 1 for d in cs_degrees]
    assert (base % 7) + 1 == shifted_degrees[0], (  # lawcheck: L028 diatonic-degree wrap (an identity), not a period clock
        f"anchor arithmetic drifted: base {base} implies opening degree "
        f"{(base % 7) + 1}, shifted degrees open on {shifted_degrees[0]}"
    )
    durs: list[Fraction] = list(pair.cs1_durations)
    cs_alt: list[int] | None = pair.cs1_alteration if shift % 7 == 0 else None  # lawcheck: L028 diatonic octave wrap (7 steps = an octave) is an identity: a whole-octave shift leaves the degrees, so the CS keeps its alteration
    return realise_statement_voices(
        voices=[
            (shifted_degrees, durs, list(pair.cs1_pitch_levels), base // 7, cs_alt),
            (list(pair.subject_degrees), list(pair.subject_durations),
             list(pair.subject_pitch_levels), _SUBJECT_ANCHOR_OCT, pair.subject_alteration),
        ],
        key=pair.home_key, metre=pair.metre,
    )


def invertibility_profile(pair: GeneratedSubjectPair) -> InvertibilityProfile:
    """Certify the pair independently at each DCP distance and return the profile.
    A pure check on the pair's concrete pitches -- no re-solve. `pair.home_key` is
    the canonical spelling context (C / Cm); the verdict is key-invariant."""
    distances: list[int] = []
    shifts: dict[int, int] = {}
    for step in DCP_DISTANCES:
        shift: int = exchange_shift(
            subject_degrees=list(pair.subject_degrees),
            subject_pitch_levels=list(pair.subject_pitch_levels),
            cs_degrees=list(pair.cs1_degrees),
            cs_pitch_levels=list(pair.cs1_pitch_levels), distance=step,
        )
        if not _derived_faults(pair=pair, distance=step, shift=shift):
            distances.append(INTERVAL_NUMBER[step])
            shifts[INTERVAL_NUMBER[step]] = shift
    return InvertibilityProfile(distances=tuple(distances), shift_by_distance=shifts)


def answer_profile(pair: GeneratedSubjectPair) -> bool:
    """True when the SECOND entry is clean AS IT SOUNDS: the countersubject transported to the answer
    (counterpoint.answer_transposition.second_entry -- accidentals included: the answer exact, the countersubject
    exact at the fifth and in the home key at the fourth)
    lifted ABOVE the answer by the octave exchange shift, carries no PAIR_GATE_HARD_KIND fault, realised
    and judged by the pair gate's authorities in the pair's own key.

    ABOVE because that is where the exposition sounds it: `standard_exposition` and
    `three_part_exposition` put counter_subject_with_answer in the voice over the answer, and the
    exordium's octave dodge keeps it strictly above on a shared body (#0408). The former gate judged it
    BELOW, the orientation that never sounds (#0391), and against an answer whose contour jumped an
    octave wherever its step changed and whose accidentals were dropped (#0436). Every answer type is
    realised, a real answer included: the second entry is its own seat, and the distance kinds
    (masked resolution, the exposed second) are seat-dependent, so the statement's certification does
    not carry over. A letter the answer and the countersubject sound in two spellings at once refuses it
    (#0463), and so does a raised leading note against its natural within a beat (M3c.3 (A)):
    the exposition sounds exactly this pair."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    notes = second_entry_notes(pair)
    return not ([f for f in check_piece(notes=notes, metre=pair.metre, voice_ranges=_UNBOUNDED_RANGE,
                                   pairs=PAIR_DEFAULT)
                 if f.kind in PAIR_GATE_HARD_KINDS] or simultaneous_false_relations(notes)
                or leading_note_relations(notes, beat_length(metre=pair.metre)))


def second_entry_notes(pair: GeneratedSubjectPair) -> list:
    """The second entry as the exposition sounds it (`answer_profile`'s docstring): the answer, and the transported
    countersubject lifted above it by the octave exchange shift, in the pair's own key. One home of the realisation
    the answer gate and the library's class count (`subject_dcp_class`) both read."""
    from counterpoint.answer_transposition import second_entry
    from theory.harmony import realise_statement_voices
    (a_deg, a_dur, a_pl, a_alt), (c_deg, c_dur, c_pl, c_alt) = second_entry(pair)
    shift: int = exchange_shift(subject_degrees=a_deg, subject_pitch_levels=a_pl, cs_degrees=c_deg,
                                cs_pitch_levels=c_pl, distance=DCP_DISTANCES[0])
    base: int = _CS_ANCHOR_OCT * 7 + (c_deg[0] - 1) + shift
    lifted: list[int] = [((d - 1 + shift) % 7) + 1 for d in c_deg]  # lawcheck: L028 diatonic-degree wrap (an identity)
    return realise_statement_voices(voices=[
        (lifted, c_dur, c_pl, base // 7, c_alt),
        (a_deg, a_dur, a_pl, _SUBJECT_ANCHOR_OCT, a_alt),
    ], key=pair.home_key, metre=pair.metre)


# --- The triple certifier (design S8 sec 4.3, nvoice_cs2_source.md) --------------------
# The three ordered pairs of a triple; each measured by the 2-voice certifier above.
TRIPLE_PAIRS: tuple[tuple[int, int], ...] = ((0, 1), (0, 2), (1, 2))
# The home vertical ordering (top-to-bottom line ids): S over CS1 over CS2, the order the layered
# solve keeps (law_freeze orders the frozen pair, the crossing law puts CS2 under both) and the
# full-texture check judges at the per-clef seat (theory.stack_seat).
_HOME_ORDER: tuple[int, ...] = (0, 1, 2)
# The six vertical orderings, the home order first: the octave-rearrangements the
# rotating-subject exposition can draw on. Octave-invertibility of every PAIR guarantees the
# verticals are consonant in each; which orderings are also free of the register-dependent
# (melodic/proximity) faults is measured and CARRIED for the deployment to consult -- it is not
# an admission gate (the seated tessitura interpenetrates ~an octave, sec 1, so a non-deployed
# rearrangement may brush a tail exposed-2nd the exposition simply does not use).
_ALL_ORDERS: tuple[tuple[int, ...], ...] = (_HOME_ORDER,) + tuple(
    p for p in permutations(_HOME_ORDER) if p != _HOME_ORDER)
# The octave interval number a pair must certify for the triple to permute (design S8 sec 2.1).
_OCTAVE_INTERVAL: int = 8
# The synthetic derivative is an abstract combination, so all three lines are declared
# unbounded to suppress spurious range faults (not a triple-invertibility fault kind).
_UNBOUNDED_TRIPLE_RANGE: dict[int, tuple[int, int]] = dict.fromkeys(
    range(len(_HOME_ORDER)), FULL_MIDI_RANGE)


@dataclass(frozen=True)
class TripleCertification:
    """The measured triple (design S8 sec 4.3): each of the three pairs' invertibility profile,
    every vertical ordering whose deployment-seated three-voice texture is clean, and the
    admission verdict -- ADMITTED iff all three pairs are octave-invertible (the guarantee that
    the verticals are consonant in every octave-rearrangement) AND the home S/CS1/CS2 tessitura
    is full-texture clean. The remaining `clean_orders` are carried for the exposition to draw
    the rotations it deploys; they are not an admission gate."""
    profiles: dict[tuple[int, int], InvertibilityProfile]
    clean_orders: tuple[tuple[int, ...], ...]
    admitted: bool


def triple_lines(
    pair: GeneratedSubjectPair,
) -> list[tuple[list[int], list[Fraction], list[int]]]:
    """The three lines (degrees, durations, pitch_levels) of a triple, indexed by line id
    (0 = S, 1 = CS1, 2 = CS2). Asserts the pair carries a CS2 (a 2-voice pair has none)."""
    assert (
        pair.cs2_degrees is not None and pair.cs2_durations is not None
        and pair.cs2_pitch_levels is not None
    ), "triple_lines needs a cs2-bearing pair (a triple), not a 2-voice pair"
    return [
        (list(pair.subject_degrees), list(pair.subject_durations),
         list(pair.subject_pitch_levels)),
        (list(pair.cs1_degrees), list(pair.cs1_durations), list(pair.cs1_pitch_levels)),
        (list(pair.cs2_degrees), list(pair.cs2_durations), list(pair.cs2_pitch_levels)),
    ]


def triple_alterations(pair: GeneratedSubjectPair) -> list[list[int] | None]:
    """The three lines' chromatic alterations, indexed by line id (0 = S, 1 = CS1, 2 = CS2),
    parallel to triple_lines -- so seat_triple sounds the solver's raised leading tone. Each
    is None on a line the solver wrote no alteration for (majors, the 1-bar frames)."""
    return [pair.subject_alteration, pair.cs1_alteration, pair.cs2_alteration]


def _pair_cast(pair: GeneratedSubjectPair, hi: int, lo: int) -> GeneratedSubjectPair:
    """The (*hi*, *lo*) line pair cast into the subject/CS1 roles invertibility_profile reads,
    so the one 2-voice certifier measures any pair of the triple -- one source, never a second
    per-pair implementation."""
    ln: list = triple_lines(pair)
    up, dn = ln[hi], ln[lo]
    alts: list = triple_alterations(pair)
    return replace(
        pair,
        subject_degrees=up[0], subject_durations=up[1], subject_pitch_levels=up[2],
        cs1_degrees=dn[0], cs1_durations=dn[1], cs1_pitch_levels=dn[2],
        subject_alteration=alts[hi], cs1_alteration=alts[lo],
    )


def triple_profiles(
    pair: GeneratedSubjectPair,
) -> dict[tuple[int, int], InvertibilityProfile]:
    """Each of the three pairs' invertibility profile, via the 2-voice certifier
    (invertibility_profile) with the two lines cast into its subject/CS1 roles. A per-pair
    profile is a 2-voice measurement (a fourth in an inverted pair is genuinely dissonant, and
    the solver enforces exactly this); the chord-context fourth relaxation belongs to the
    full-texture permutation check, not to the isolated pair."""
    return {(hi, lo): invertibility_profile(_pair_cast(pair, hi, lo)) for (hi, lo) in TRIPLE_PAIRS}


def _order_clean(
    pair: GeneratedSubjectPair, order: tuple[int, ...], key: str, metre: tuple[int, int],
) -> bool:
    """True if the three lines seated in *order* (the DEPLOYMENT seating -- each line on its own
    clef by theory.stack_seat, the same geometry the demo renders) carry no triple-invertibility
    hard fault. Judged, like the pair certifier, by the real check_piece, whose chord-context
    fourth relaxation (R2.6(a)) accepts a legitimate 6/3 the re-seating can create."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    notes = seat_triple(lines=triple_lines(pair), order=order, key=key, metre=metre,
                        alterations=triple_alterations(pair))
    faults = check_piece(notes=notes, metre=metre, voice_ranges=_UNBOUNDED_TRIPLE_RANGE, pairs=PAIR_DEFAULT)
    return not [f for f in faults if f.kind in PAIR_GATE_HARD_KINDS]


def clean_orders(
    pair: GeneratedSubjectPair, key: str, metre: tuple[int, int],
) -> tuple[tuple[int, ...], ...]:
    """The vertical orderings (of the six, home first) whose deployment-seated three-voice
    texture is counterpoint-clean."""
    return tuple(o for o in _ALL_ORDERS if _order_clean(pair, o, key, metre))


def certify_triple(
    pair: GeneratedSubjectPair, key: str, metre: tuple[int, int],
) -> TripleCertification:
    """Certify a triple (design S8 sec 4.3): the three per-pair invertibility profiles, the
    clean deployment orderings, and the admission verdict. ADMITTED iff every pair is
    octave-invertible (8 in its profile -- the guarantee the verticals stay consonant in every
    octave-rearrangement) AND the home S/CS1/CS2 tessitura is full-texture clean. The other
    clean orderings are carried for the exposition to draw its rotations from, not required."""
    profiles = triple_profiles(pair)
    orders = clean_orders(pair, key, metre)
    admitted = (
        all(_OCTAVE_INTERVAL in profiles[p].distances for p in TRIPLE_PAIRS)
        and _HOME_ORDER in orders
    )
    return TripleCertification(profiles=profiles, clean_orders=orders, admitted=admitted)
