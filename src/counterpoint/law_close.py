"""THE CLOSE's chord law (operator rulings 2026-09-30, countersubject_close.md).

Every countersubject closes WITH its subject: its last note is struck with the subject's last note and
held to the end of the frame (`rhythm_draw.draw_closing_durations` for the solved lines,
`cs_build_rhythm.draw_rhythm` for the constructed one). What those final notes sound together is this law.

WHICH CHORD (`closing_chords`). The HOME chord -- the frame's final chord, I on a one-bar frame -- or IV
(iv in minor), in any inversion. A subject whose last note lies in neither closes on the primary chord that
holds it instead: V for a subject ending on the 2nd or the leading tone (23% of the re-swept one-bar
subjects, which end where Bach's do), I for one ending on the 3rd over a frame whose final chord is V. The
three primary chords hold every note of the scale, so every diatonic ending has a close.

WHAT SOUNDS (`closes`). Three voices sound that chord COMPLETE -- root, third and fifth each present. Two
voices sound two DIFFERENT notes of it (a third, sixth, fifth or fourth, never a unison or an octave), so a
third voice can complete it.

The operator's ear chose both halves. Of the five committed three-voice prizes whose lines already ended
together, the two that end on a complete home chord (its fifth in the bass) and on a complete IV sounded
finished; the three ending on an augmented chord, a minor-ninth clash and a bare third did not. Over the
first sweep with the close, blind Bob heard the lines arrive together but the endings on iii and vi as "a
shrug, not a close", and the operator then ruled the home chord or IV, with V only where the subject leaves
no other choice. The surrounding laws still bind the close as they bind every cell, so this law narrows the
final vertical, never widens it.
"""
from itertools import product

from ortools.sat.python import cp_model

from common.domain_model_parts import PITCH_CLASSES
from counterpoint.model_grid import GridModel
from theory.grid_harmony import dominant_triad_pcs, triad_pcs

# The major and the minor triad above a root, in semitones.
_TRIAD_SHAPES: tuple[tuple[int, int, int], ...] = ((0, 4, 7), (0, 3, 7))
_PAIR: int = 2
_TRIPLE: int = 3
_TONIC_DEGREE: int = 1
_SUBDOMINANT_DEGREE: int = 4
# The voice every countersubject fill freezes its subject to (solve_complex, solve_layered).
_SUBJECT_VOICE: int = 0


def closing_triads() -> frozenset[frozenset[int]]:
    """Every major and minor triad, as its set of three pitch classes."""
    return frozenset(frozenset((root + step) % PITCH_CLASSES for step in shape)  # lawcheck: L028 pitch-class fold
                     for root in range(PITCH_CLASSES) for shape in _TRIAD_SHAPES)


_TRIADS: frozenset[frozenset[int]] = closing_triads()


def closing_chords(*, key: str, home: frozenset[int], subject_pc: int) -> frozenset[frozenset[int]]:
    """The chords a close over *key* may sound when the frame's final chord is *home* and the subject's
    last pitch class is *subject_pc*: the home chord or IV; else the primary chord (I or V) holding it."""
    assert home in _TRIADS, f"the frame's final chord {sorted(home)} is not a major or minor triad"
    preferred: frozenset[frozenset[int]] = frozenset({home, triad_pcs(key, _SUBDOMINANT_DEGREE)})
    if any(subject_pc in chord for chord in preferred):
        return preferred
    holding: frozenset[frozenset[int]] = frozenset(
        chord for chord in (triad_pcs(key, _TONIC_DEGREE), dominant_triad_pcs(key)) if subject_pc in chord)
    assert holding, (
        f"the subject's last pitch class {subject_pc} lies in none of the primary chords of {key}: a subject "
        f"must end on a note of its scale to be closed by a countersubject")
    return holding


def closes(pcs: tuple[int, ...], chords: frozenset[frozenset[int]]) -> bool:
    """Whether these final pitch classes CLOSE on one of *chords*: three voices on a complete chord, two voices
    on two different notes of one."""
    assert len(pcs) in (_PAIR, _TRIPLE), f"the close is stated for two or three voices, got {len(pcs)}"
    assert all(0 <= pc < PITCH_CLASSES for pc in pcs), f"pitch classes run 0-11, got {pcs}"
    if len(pcs) == _TRIPLE:
        return frozenset(pcs) in chords
    return pcs[0] != pcs[1] and any(frozenset(pcs) <= chord for chord in chords)


def add_final_chord(gm: GridModel) -> None:
    """Bind the frame's last cell -- where every voice sounds its closing note -- to a close: the voices'
    realised pitch classes one of the tuples `closes` admits over the chords `closing_chords` allows for the
    frozen subject's (voice 0's) last note. A subject note outside the scale admits no tuple."""
    last: int = gm.n_cells - 1
    slot = gm.frame.slots[gm.geom.slot_ix[last]]
    covered: frozenset[int] = frozenset().union(
        triad_pcs(slot.local_key, _TONIC_DEGREE), triad_pcs(slot.local_key, _SUBDOMINANT_DEGREE),
        dominant_triad_pcs(slot.local_key))
    pcs: list[cp_model.IntVar] = []
    for v in range(gm.n_voices):
        pc: cp_model.IntVar = gm.model.new_int_var(0, PITCH_CLASSES - 1, f"close_pc_{v}")
        gm.model.add_modulo_equality(pc, gm.midi[v][last], PITCH_CLASSES)
        pcs.append(pc)
    chords_by_pc: dict[int, frozenset[frozenset[int]]] = {
        pc: closing_chords(key=slot.local_key, home=slot.chord_pcs, subject_pc=pc) for pc in covered}
    table: list[tuple[int, ...]] = [
        t for t in product(range(PITCH_CLASSES), repeat=gm.n_voices)
        if t[_SUBJECT_VOICE] in chords_by_pc and closes(t, chords_by_pc[t[_SUBJECT_VOICE]])]
    gm.model.add_allowed_assignments(pcs, table)
