"""THE NOTE THAT SOUNDS LONG TAKES THE CONSONANCE (#0508, operator ruling 2026-09-21, half one).

Blind Bob on `prelude --affect klage --seed 1001`: *"it systematically assigns consonance to the
sixteenth and dissonance to the note that actually sounds, which is why forty bars of C minor
produce no grief."* The ruling: the note that sounds long takes the consonance; the quick flick
may take the clash.

**Why nothing did it before.** The figure had ONE vertical rule, `spun_cell.spin_bar_figure`'s
strong-beat snap, and it is arithmetic, not taste, that it picks the wrong member: BWV 922's cell
is `1/16 3/16 1/16 3/16` in 2/4, so its flicks start on the barline and the half bar and its held
notes on neither. The snap fired on the flick every bar and never on the note being held. And the
weave (`spun_weave`) then took the held note -- the only weak onset in a half-bar window -- for the
seventh or diminished fifth the chord owed, so a sustained clash was being PUT there.

**What LONG means.** Longer than its own statement's shortest value, and at least the vertical
floor (`PIECE_VERTICAL_MIN_DURATION`). Relative to the figure rather than to an authored threshold
(L029), so a cell of ONE note value has no long note and is untouched -- the 2026-07-13 ruling
(snapping the fast notes flattened the subject) stands for every running uniform figure.

**What CONSONANCE means -- ruling (B), 2026-09-22: consonance is with what SOUNDS.** A long note
snaps to the nearest chord tone of its window's slot that is a consonance (semitone class
`PIECE_CONSONANT_SEMITONE_CLASSES`) against the bass sounding under it; the search is
`spun_cell.SNAP_SEARCH`, the strong-beat snap's own. A chord tone is not enough: a seventh or a
diminished fifth is a chord tone and a clash. The bass is:

* the slot's ROOT when the figure runs above -- the second voice is seated AFTER the figure and
  against it, so the one planned fact about it is the root statement (`RootPin`; Bach omits the
  root in 0.00% of 23,470 strict-two-voice windows);
* the figure's OWN note when the figure is the bass, so every chord tone qualifies.

The ruling was framed on a PEDAL (seed 1001 bar 31, a slot chord tone a fourth over a held D2).
The spun path has no pedal slot to read -- a pedal block is the `pedal` family, an arpeggio over
`realize_span`, and never carries a spun cell -- so the one input here is the sounding bass pitch
class itself, and a pedal is simply a bass that is not the slot's root. Bar 31 today is a held
root, and the rule reads it.

**Ruling (A), 2026-09-22: the snap never mints a `literal_repeat`.** Seed 1018 bar 23 (BWV 924a,
four `1/16 1/16 1/8` groups a bar): two groups were already identical, and snapping the fourth
group's long note made it the THIRD copy -- the checker's hard error. A target is declined when it
adds a loop to the voice's stream that the note's own pitch does not, judged by the checker's own
`find_loops(hard=True)` so the two cannot drift apart (L017), on natural MIDI as the family's
parallel veto reads it (`spun_carry.bar_spun_carry`). When no target survives, the note keeps its
pitch -- never a degraded one (L021/L030). The horizon is the span: `prior` is this voice's notes
earlier in the span, and a window's own later notes are in view, so a loop that a snap would
complete from inside the span is refused; one straddling a span seam is not seen.

One pass over a chord window's ASSEMBLED figure (the re-fitted tail and the statements that start
in it), run after both of the strong-beat snap sites and before the weave and the second voice --
so the rule has one home, sees the groups the refit makes beside the ones the rotation makes, and
the second voice seats against the notes that actually sound. Its own module because `spun_cell`
and `spun_weave` sit at the M008 cap. Determinism (A005): a pure function of its inputs; no RNG.
"""
from __future__ import annotations

from fractions import Fraction

from checker.repetition import RepetitionWarning, find_loops
from common.constants import (
    CHROMATIC_RAISE_SEMITONES,
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_VERTICAL_MIN_DURATION,
)
from common.domain import HarmonicSlot, Note
from realizer.spun_cell import (
    _DIATONIC_DEGREES,
    SNAP_SEARCH,
    RawNote,
    _sounding_pc,
    chord_snap_offsets,
)
from realizer.spun_weave import figure_position
from register.skeleton import PosMidi

# The one voice the loop scan is handed: it reads a single stream, so any index names it.
_SCAN_VOICE: int = 0
_PITCH_CLASSES: int = 12


def long_indices(*, notes: list[RawNote], shortest: Fraction) -> frozenset[int]:
    """The indices of *notes* that sound LONG: longer than *shortest* (the statement's own shortest
    value) and at least the vertical floor. The weave reads this too, so it never lays a clash on a
    note this rule has made consonant."""
    assert shortest > 0, f"a statement's shortest note value must be positive, got {shortest}"
    return frozenset(
        k for k, (_o, d, _m, _g) in enumerate(notes)
        if d > shortest and d >= PIECE_VERTICAL_MIN_DURATION)


def consonant_rungs(
    *, slot: HarmonicSlot, base_pos: int, pos_midi: PosMidi, under: int | None,
) -> frozenset[int]:
    """The diatonic offsets above *base_pos* (the chord's seated root) a long note may land on:
    the slot's chord tones (`chord_snap_offsets`) that are consonant against *under*, the pitch
    class of the bass sounding beneath the figure -- or all of them where *under* is None, the
    figure being the bass itself."""
    rungs: frozenset[int] = chord_snap_offsets(slot=slot, base_pos=base_pos, pos_midi=pos_midi)
    if under is None:
        return rungs
    assert 0 <= under < _PITCH_CLASSES, f"the sounding bass is a pitch class, got {under}"
    return frozenset(
        d for d in rungs
        if (_sounding_pc(natural_midi=pos_midi(base_pos + d), slot=slot) - under)
        % _PITCH_CLASSES in PIECE_CONSONANT_SEMITONE_CLASSES)


def sounding_bass(*, slot: HarmonicSlot, figure_is_bass: bool) -> int | None:
    """The pitch class of the bass sounding under the spun figure in *slot*'s window: the slot's
    ROOT when the figure runs above (the second voice's planned root statement), None when the
    figure IS the bass (module docstring). A pedal would be read here, and the spun path has none."""
    return None if figure_is_bass else slot.root_pc


def take_the_consonance(
    *, notes: list[RawNote], shortest: Fraction, slot: HarmonicSlot, base_pos: int,
    pos_midi: PosMidi, under: int | None, prior: tuple[RawNote, ...],
    metre: tuple[int, int], inst_low: int, inst_high: int,
) -> list[RawNote]:
    """One chord window's figure *notes* with every long note on a chord tone consonant with
    *under*, the bass sounding beneath (`sounding_bass`; module docstring). *prior* is this
    voice's notes earlier in the span, the literal-repeat guard's history."""
    rungs: frozenset[int] = consonant_rungs(
        slot=slot, base_pos=base_pos, pos_midi=pos_midi, under=under)
    out: list[RawNote] = list(notes)
    for k in sorted(long_indices(notes=notes, shortest=shortest)):
        out[k] = _consonant_note(
            out=out, k=k, rungs=rungs, base_pos=base_pos, pos_midi=pos_midi, prior=list(prior),
            metre=metre, inst_low=inst_low, inst_high=inst_high)
    return out


def _consonant_note(
    *, out: list[RawNote], k: int, rungs: frozenset[int], base_pos: int, pos_midi: PosMidi,
    prior: list[RawNote], metre: tuple[int, int], inst_low: int, inst_high: int,
) -> RawNote:
    """Note *k* of *out* on the nearest consonant rung in compass that adds no literal-repeat
    loop -- or unchanged, where it is on one already or no rung survives."""
    onset, dur, midi, degree = out[k]
    pos: int = figure_position(midi=midi, degree=degree, pos_midi=pos_midi)
    if (pos - base_pos) % _DIATONIC_DEGREES in rungs:  # lawcheck: L028 diatonic-octave residue, position space
        return out[k]
    targets: list[int] = [
        pos + d for d in SNAP_SEARCH
        if (pos + d - base_pos) % _DIATONIC_DEGREES in rungs  # lawcheck: L028 diatonic-octave residue, position space
        and inst_low <= pos_midi(pos + d) <= inst_high - CHROMATIC_RAISE_SEMITONES]
    if not targets:
        return out[k]
    held: frozenset[RepetitionWarning] = _loops(notes=prior + out, metre=metre)
    for t in targets:
        trial: RawNote = (onset, dur, pos_midi(t), (t % _DIATONIC_DEGREES) + 1)  # lawcheck: L028 position -> degree stamp, the family convention
        if not _loops(notes=prior + out[:k] + [trial] + out[k + 1:], metre=metre) - held:
            return trial
    return out[k]


def _loops(*, notes: list[RawNote], metre: tuple[int, int]) -> frozenset[RepetitionWarning]:
    """The hard literal-repeat loops in one voice's *notes* -- the checker's own reading."""
    return frozenset(find_loops(
        by_voice={_SCAN_VOICE: [Note(pitch=m, onset=o, duration=d, voice=_SCAN_VOICE, degree=g)
                                for o, d, m, g in notes]},
        metre=metre, hard=True))
