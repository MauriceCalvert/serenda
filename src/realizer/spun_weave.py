"""The figure's QUALITY-TONE decoration: each essential quality tone the bar's chord owes
(a seventh, a dim/aug fifth -- `quality_tone_pcs`) that the spun cell's literal walk missed
takes ONE weak onset of the figure (root_pin.md Stage 3, the decoration tier).

Why the FIGURE, and why WEAK onsets. The corpus refutes buying statement with time (Bach
gives a dom7 the same quarter-note span as a triad -- root_pin.md, the "more time"
refutation): the space is the onsets within the span, and only the figure reliably has
them. No second voice can be the owner -- the held support draws root/third/fifth only
(a drone on a seventh would be a sustained accented dissonance), the parallel shadow is
locked a 6th to the figure, and the moving peer's `states_want` bias is a preference that
loses exactly on the hard chords (measured 2026-08-26: all seven residual
`chord_not_stated` faults after Stage 2 were quality-tone misses across three textures).
A dissonant quality tone belongs UNACCENTED -- the seventh/dim-fifth as an idiomatic
passing/arrival tone -- so the weave never touches a strong beat (R015's scope), never the
bar's opening note (the Stage-2 opening contract: the root for a figure on the foundation part,
the third for any other), and moves the nearest eligible note by the least displacement. The two failed
Stage-3 attempts (the 2026-08-25 handoff) both rewrote STRONG beats and broke the
figure<->second-voice contract; this is the complement they left untouched.

Co-design by ordering: fill 1 weaves the runner (`realizer.spun_bar.bar_fig_notes`, read by
`planner.spun_runner_geometry`) BEFORE fill 2 plans the second voice, so every consonance/clearance/parallel
choice the support/peer/shadow makes is against the figure that actually sounds. The bar's register envelope may widen only on the figure's free side
(away from the second voice) or by a tone toward it, so the second voice's room survives.

Honest ceiling: a bar with no eligible candidate (no weak onset in the slot's window, or
every realization out of compass / stuttering / past the displacement cap) is returned
unchanged -- the checker still reports it, as a warning (`chord_not_stated` is in
PIECE_WARNING_KINDS). The Stage-5 checker-throw is ABANDONED, not deferred (operator ruling
2026-08-26, root_pin.md banner; corrected 2026-09-15).

Determinism (A005): a pure function of the drawn cell's notes and the slot; no RNG.
"""
from common.constants import PIECE_STEP_MAX_SEMITONES, PIECE_VERTICAL_MIN_DURATION
from common.domain import HarmonicSlot
from register.skeleton import PosMidi
from common.domain_line_plan import RawNote
from realizer.spun_cell import _DIATONIC_DEGREES
from register.chord_snap import sounding_pc
from theory.chord_spelling import quality_tone_pcs
from theory.metre import is_strong_beat_onset

# The most diatonic steps a woven note may move (a fourth): beyond it the cell's contour is
# being rewritten, not decorated -- the flattening the 2026-07-13 ruling forbids. Every one
# of the measured residual bars closes within 2.
_MAX_WEAVE_DISPLACEMENT: int = 3
# How far (semitones) a woven note may widen the bar's envelope TOWARD the second voice.
# The free side (away from it) is open -- the second voice seats after the weave and reads
# the woven extreme -- but the toward side shrinks its room, so it is capped at a tone,
# well inside the ruled clearance (FIGURATION_SUPPORT_CLEARANCE, a minor 6th).
_TOWARD_ENVELOPE_MAX: int = 2


def figure_position(*, midi: int, degree: int, pos_midi: PosMidi) -> int:
    """The diatonic position of a figure note from its MIDI + degree: the position is
    ``octave * 7 + (degree - 1)`` and pos_midi maps it back to *midi*, so the octave is the
    one that reproduces *midi*. Diatonic by construction (the figure is spun in position
    space) -- the inverse of the family's ``(pos % 7) + 1`` degree stamp. Its two consumers
    are the weave below and the parallel shadow (whose locked 6th tracks the figure in
    position space); it lives here rather than in spun_cell only because that module sits on
    the M008 cap. It THROWS on a chromatic note, which no spun figure emits."""
    base: int = degree - 1
    for octave in range(0, 12):
        pos: int = octave * _DIATONIC_DEGREES + base
        if pos_midi(pos) == midi:
            return pos
    assert False, (
        f"no diatonic position of degree {degree} maps to figure MIDI {midi} -- the caller "
        f"expects a diatonic figure (spun in position space); a chromatic figure note reached here")


def _envelope_class(*, nat: int, lo: int, hi: int, figure_below: bool) -> "int | None":
    """Rank a woven pitch against the bar's original envelope [lo, hi]: 0 inside, 1 widening
    on the figure's FREE side (up for a figure above its second voice, down for one below it), 2 widening
    toward the second voice by at most `_TOWARD_ENVELOPE_MAX` semitones, None (rejected)
    beyond that."""
    if lo <= nat <= hi:
        return 0
    if (nat < lo) if figure_below else (nat > hi):
        return 1
    toward: int = (nat - hi) if figure_below else (lo - nat)
    return 2 if toward <= _TOWARD_ENVELOPE_MAX else None


def _guarded(*, out: list[RawNote], idx: int, target: int, pc: int, slot: HarmonicSlot,
             pos_midi: PosMidi, lo: int, hi: int, figure_below: bool,
             inst_low: int, inst_high: int) -> "tuple | None":
    """One (note, target-position) candidate as its ranking tuple, or None where a guard
    rejects it: displacement cap, spelled compass, the stutter guard (never equal to an
    adjacent note), and envelope discipline (`_envelope_class`). The tuple sorts by
    displacement, then a step-tie to a neighbour (the passing/neighbour idiom), then
    envelope class, then the LATER onset (the seventh leans toward the chord change)."""
    onset, _dur, midi, degree = out[idx]
    pos: int = figure_position(midi=midi, degree=degree, pos_midi=pos_midi)
    disp: int = abs(target - pos)
    if disp == 0 or disp > _MAX_WEAVE_DISPLACEMENT:
        return None
    nat: int = pos_midi(target)
    alt: int = ((pc - nat) % 12 + 6) % 12 - 6  # lawcheck: L028 signed pc fold: the semitone the speller will apply
    assert alt in (-1, 0, 1), (
        f"a degree of slot at {slot.start} sounds pc {pc} yet its natural midi {nat} is "
        f"{alt} semitones away -- an alteration beyond one semitone is not a raise/lowering; "
        f"the slot's alteration channel is corrupt")
    if not inst_low <= nat + alt <= inst_high:
        return None
    if nat == out[idx - 1][2]:
        return None                          # stutter against the previous note
    if idx + 1 < len(out) and nat == out[idx + 1][2]:
        return None                          # stutter against the next note
    env: "int | None" = _envelope_class(nat=nat, lo=lo, hi=hi, figure_below=figure_below)
    if env is None:
        return None
    tie: int = 0 if (
        abs(nat - out[idx - 1][2]) <= PIECE_STEP_MAX_SEMITONES
        or (idx + 1 < len(out) and abs(nat - out[idx + 1][2]) <= PIECE_STEP_MAX_SEMITONES)
    ) else 1
    return (disp, tie, env, -onset, idx, target)


def _best_candidate(*, out: list[RawNote], woven: set[int], pc: int, degrees: list[int],
                    slot: HarmonicSlot, base_pos: int, metre: tuple[int, int],
                    pos_midi: PosMidi, lo: int, hi: int, figure_below: bool,
                    inst_low: int, inst_high: int, short_only: bool = False) -> "tuple | None":
    """The minimal ranking tuple over every eligible (note, realization) pair for one owed
    tone -- a non-opening note (never index 0), attacked on a WEAK onset, inside the slot's
    own window (a sub-bar slot weaves only its own half), at most one weave per note, and where
    *short_only* no longer than a sixteenth; the two nearest position-realizations of each sounding
    degree are offered to `_guarded`."""
    best: "tuple | None" = None
    for idx in range(1, len(out)):
        onset = out[idx][0]
        if idx in woven or not slot.start <= onset < slot.end:
            continue
        if short_only and out[idx][1] > PIECE_VERTICAL_MIN_DURATION:
            continue
        if is_strong_beat_onset(onset=onset, metre=metre):
            continue
        pos: int = figure_position(midi=out[idx][2], degree=out[idx][3], pos_midi=pos_midi)
        for d in degrees:
            delta: int = (base_pos + d - pos) % _DIATONIC_DEGREES  # lawcheck: L028 diatonic-octave residue, position space
            for target in (pos + delta, pos + delta - _DIATONIC_DEGREES):
                cand: "tuple | None" = _guarded(
                    out=out, idx=idx, target=target, pc=pc, slot=slot, pos_midi=pos_midi,
                    lo=lo, hi=hi, figure_below=figure_below,
                    inst_low=inst_low, inst_high=inst_high)
                if cand is not None and (best is None or cand < best):
                    best = cand
    return best


def weave_quality_tones(
    *, notes: list[RawNote], slot: HarmonicSlot, base_pos: int, metre: tuple[int, int],
    pos_midi: PosMidi, figure_below: bool, inst_low: int, inst_high: int, short_only: bool = False,
) -> list[RawNote]:
    """One bar's figure notes with the slot's still-unstated quality tones woven onto weak
    onsets -- or byte-identical where the slot is a plain triad, the figure already states
    them, or no candidate passes the guards (`_best_candidate` / `_guarded`). *figure_below* is the
    envelope's side: the figure sounds BELOW its second voice (the planned texture's runner does not sit
    above its principal, `SpanTexture.runner_above`), so its free side is down. *short_only* (a
    sectional-rhythm span): a quality tone goes only onto a note no longer than a sixteenth -- a held
    note is a consonant chord member (`register.chord_snap.figure_note_position`), so a seventh never
    rings for an eighth against the bass; with no short candidate it stays owed (`chord_not_stated`, a warning)."""
    quality: frozenset[int] = quality_tone_pcs(chord_pcs=slot.chord_pcs, root_pc=slot.root_pc)
    if not quality or len(notes) < 2:
        return notes
    sounded: frozenset[int] = frozenset(
        sounding_pc(natural_midi=m, slot=slot)
        for o, _d, m, _g in notes if slot.start <= o < slot.end)
    owed: frozenset[int] = quality - sounded
    if not owed:
        return notes
    reached: dict[int, int] = {
        d: sounding_pc(natural_midi=pos_midi(base_pos + d), slot=slot)
        for d in range(_DIATONIC_DEGREES)
    }
    unreachable: frozenset[int] = owed - frozenset(reached.values())
    assert not unreachable, (
        f"slot at {slot.start} ({slot.numeral} in {slot.local_key!r}) owes quality tone(s) "
        f"{sorted(unreachable)} that no diatonic degree of the span's frame reaches, even after "
        f"its declared alterations (raised {sorted(slot.raised_natural_pcs)}). The chord and "
        f"the alteration channel disagree -- there is no lowering channel (#0360); "
        f"fix the planner that built this slot (the same contract chord_snap_offsets enforces)."
    )
    lo: int = min(m for _o, _d, m, _g in notes)
    hi: int = max(m for _o, _d, m, _g in notes)
    out: list[RawNote] = list(notes)
    woven: set[int] = set()
    for pc in sorted(owed):
        best: "tuple | None" = _best_candidate(
            out=out, woven=woven, pc=pc, degrees=[d for d, p in reached.items() if p == pc],
            slot=slot, base_pos=base_pos, metre=metre, pos_midi=pos_midi, lo=lo, hi=hi,
            figure_below=figure_below, inst_low=inst_low, inst_high=inst_high, short_only=short_only)
        if best is None:
            continue        # the honest ceiling: this tone stays owed and the bar unchanged
        idx: int = best[4]
        target: int = best[5]
        onset, dur, _midi, _degree = out[idx]
        out[idx] = (onset, dur, pos_midi(target), (target % _DIATONIC_DEGREES) + 1)  # lawcheck: L028 position -> degree stamp, the family convention
        woven.add(idx)
    return out
