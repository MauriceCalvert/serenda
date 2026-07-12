"""The far-point complex (B7) and the evasion bar (B6B's last bar):
augmented-head stations in one-beat canon, the pedal bariolage, the dim7
plateau with its keyboard-echo bar, and the cadenza gate closing on a bare
minor quarter before the third-relation splice (bwv1054_grammar.md S5/S6).
"""

from fractions import Fraction

from common.domain import HarmonicSlot, Note
from grammar.emit import (
    Frame, HALF, LH, LH_COMPASS, LH_SOLO_TARGET, LH_TUTTI_TARGET, QUARTER, RH,
    RH_COMPASS, RH_SOLO_TARGET, S8, S16, bar_onset, chord_steps, emit,
    octave_below, root_pos, slot_of,
)
from grammar.tables import cell_rows

_PAIRS_PER_BAR: int = 8
# Bariolage LH register shapes as 0/1 pedal/upper selectors (rationale with
# the data in data/grammars/ritornello/cells.yaml).
_BARIOLAGE_MASKS: tuple[tuple[int, ...], ...] = cell_rows("bariolage_masks")
# The bariolage pedal's upper octave stays below this MIDI: a hard margin
# under the RH streams so the pedal never crosses the fixed voice (L004).
_PEDAL_UPPER_CAP_MIDI: int = 60


def station_bar(notes: list[Note], *, frame: Frame, bar_index: int) -> None:
    """The far-point (B7) station as a SUSTAINED HARMONIC PILLAR, not an
    arrival gesture: both hands hold the station triad in re-struck halves (the
    engine's sustain idiom -- VALID_DURATIONS caps at a half, L006), the upper
    voice settling fifth -> third rather than unfolding the triad UPWARD.

    The former one-beat quarter-note canon (root->third->fifth over a lagging
    answer) read in two voices as a thin *arrival* landing just before B7's
    four-bar dominant pedal -- "dominant preparation after the arrival it
    should prepare" (finding #0146). Held as a pillar it reads as a bar-long
    harmonic freeze (the witness's orchestral station is a sustained chord),
    so the following bariolage pedal prepares the cadence rather than trailing
    a false arrival."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    rh: tuple[int, ...] = chord_steps(
        frame=frame, slot=slot,
        from_pos=root_pos(frame=frame, slot=slot, target_midi=RH_SOLO_TARGET - 4),
        count=3, step=1,
    )
    # Upper pillar: the sonorous fifth held, then settling to the third -- a
    # relaxation, the exact opposite of the old ascending arrival climb.
    emit(notes, frame=frame, voice=RH, onset=onset, dur=HALF, pos=rh[2])
    emit(notes, frame=frame, voice=RH, onset=onset + HALF, dur=HALF, pos=rh[1])
    # Bass pillar: the station root re-struck at the half (a sustained bar,
    # not a re-attacked figure), anchoring the freeze under the upper voice.
    lh: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET)
    emit(notes, frame=frame, voice=LH, onset=onset, dur=HALF, pos=lh)
    emit(notes, frame=frame, voice=LH, onset=onset + HALF, dur=HALF, pos=lh)


def bariolage_bar(notes: list[Note], *, frame: Frame, bar_index: int,
                  climb: int) -> None:
    """PEDAL-BARIOLAGE: RH alternates a fixed stream with a line sitting
    `climb` steps above its base (one step higher per bar); LH oscillates the
    pedal root against the slot's members (V7 vs tonic 6-4 halves)."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    fixed: int = root_pos(frame=frame, slot=slot, target_midi=RH_SOLO_TARGET - 3)
    for i in range(2 * _PAIRS_PER_BAR):
        # The moving stream dips to its lower neighbour every fourth pair:
        # still two-stream bariolage, never one constant alternation string.
        line: int = fixed + 2 + climb - (1 if i % 8 == 7 else 0)
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=fixed if i % 2 == 0 else line)
    # LH: pedal anchored on the beats (oblique), the half-slot's members
    # oscillating on the off-8ths -- the V7 / tonic-6-4 alternation lives in
    # the bass again without a bare five-bar pedal (operator, 2026-07-09).
    pedal: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET - 5)
    # LH: ONE pitch class only (any bass line here correlates with the RH's
    # constant two-stream alternation and makes parallel 12ths), but the
    # register SHAPE rotates per bar+half -- a living pedal, not a drone,
    # and never a literal loop (operator, 2026-07-09).
    upper: int = pedal + 7 if frame.pos_midi(pedal + 7) <= _PEDAL_UPPER_CAP_MIDI else pedal
    for hi, half in enumerate((Fraction(0), HALF)):
        mask: tuple[int, ...] = _BARIOLAGE_MASKS[(2 * climb + hi)
                                                 % len(_BARIOLAGE_MASKS)]
        for i, bit in enumerate(mask):
            emit(notes, frame=frame, voice=LH, onset=onset + half + i * S8,
                 dur=S8, pos=upper if bit else pedal)


def dim7_bar(notes: list[Note], *, frame: Frame, bar_index: int,
             echo_octave_down: bool) -> None:
    """The dim7 plateau: paired-16th RH descent through the stack over the
    frozen bass; the second bar is the keyboard echo an octave down."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    drop: int = 7 if echo_octave_down else 0
    top: int = root_pos(frame=frame, slot=slot,
                        target_midi=RH_COMPASS[1] - 4) - drop
    members: tuple[int, ...] = chord_steps(frame=frame, slot=slot,
                                           from_pos=top, count=8, step=-1)
    for i in range(_PAIRS_PER_BAR):
        m: int = members[i // 2]
        nxt: int = members[i // 2 + 1] if i // 2 + 1 < len(members) else m - 1
        emit(notes, frame=frame, voice=RH, onset=onset + 2 * i * S16, dur=S16,
             pos=m)
        emit(notes, frame=frame, voice=RH, onset=onset + (2 * i + 1) * S16,
             dur=S16, pos=nxt if i % 2 == 0 else m - 1)
    broot: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET - 8)
    if echo_octave_down:
        broot = octave_below(frame=frame, pos=broot, voice=LH)
    emit(notes, frame=frame, voice=LH, onset=onset, dur=HALF, pos=broot)
    emit(notes, frame=frame, voice=LH, onset=onset + HALF, dur=HALF, pos=broot)


def gate_bars(notes: list[Note], *, frame: Frame, first_bar_index: int) -> None:
    """The cadenza gate: the summit touch over written silence, the answering
    LH line, the ~2-octave sweep, the bare minor quarter-chord on beat 3."""
    onset: Fraction = bar_onset(frame=frame, bar_index=first_bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    peak: int = root_pos(frame=frame, slot=slot, target_midi=RH_COMPASS[1] - 2)
    emit(notes, frame=frame, voice=RH, onset=onset, dur=QUARTER, pos=peak - 1)
    emit(notes, frame=frame, voice=RH, onset=onset + QUARTER, dur=QUARTER,
         pos=peak)
    lh_base: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET)
    for i in range(4):
        emit(notes, frame=frame, voice=LH, onset=onset + HALF + i * S8, dur=S8,
             pos=lh_base + i)
    onset2: Fraction = onset + 1
    sweep: tuple[int, ...] = tuple(peak - 1 - i for i in range(8))
    for i, p in enumerate(sweep):
        emit(notes, frame=frame, voice=RH, onset=onset2 + i * S16, dur=S16,
             pos=p)
    tslot: HarmonicSlot = slot_of(frame=frame, onset=onset2 + HALF)
    # The bare chord lands RH on the THIRD (never the root an octave over the
    # LH): the splice into the da capo hammer must not move in octaves.
    third: int = chord_steps(
        frame=frame, slot=tslot,
        from_pos=root_pos(frame=frame, slot=tslot,
                          target_midi=RH_SOLO_TARGET - 7) + 1,
        count=1, step=1,
    )[0]
    emit(notes, frame=frame, voice=RH, onset=onset2 + HALF, dur=QUARTER,
         pos=third)
    # The bare-chord LH lands LOW and contrary to the RH's rise -- the splice
    # chord must not arrive by parallel octaves. Compass-lifted if the low
    # octave undershoots.
    low_root: int = root_pos(frame=frame, slot=tslot,
                             target_midi=LH_SOLO_TARGET - 12)
    if frame.pos_midi(low_root) < LH_COMPASS[0]:
        low_root += 7
    emit(notes, frame=frame, voice=LH, onset=onset2 + HALF, dur=QUARTER,
         pos=low_root)


def evasion_bar(notes: list[Note], *, frame: Frame, bar_index: int) -> None:
    """The EVADED arrival: LH quarters leave degree 5 by step-descent into the
    far dominant's third (the slot licenses the raised members); RH keeps the
    16th motor running on the new chord above."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    home_dom: HarmonicSlot = slot_of(frame=frame, onset=onset)
    far_dom: HarmonicSlot = slot_of(frame=frame, onset=onset + QUARTER)
    start: int = root_pos(frame=frame, slot=home_dom, target_midi=LH_SOLO_TARGET)
    emit(notes, frame=frame, voice=LH, onset=onset, dur=QUARTER, pos=start)
    for i in range(3):
        emit(notes, frame=frame, voice=LH, onset=onset + (i + 1) * QUARTER,
             dur=QUARTER, pos=start - 1 - i)
    members: tuple[int, ...] = chord_steps(
        frame=frame, slot=far_dom,
        from_pos=root_pos(frame=frame, slot=far_dom, target_midi=RH_SOLO_TARGET),
        count=4, step=1,
    )
    for i, m in enumerate((1, 0, 1, 3)):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=members[m])
    # The tail RISES to the chord fifth: the following station opens on its
    # third two octaves over the LH -- an octave-parallel descent into it is
    # the one thing this seam must not do.
    for half_i in range(12):
        m2: int = (1, 0, 1, 3, 2, 3, 1, 0, 1, 0, 1, 2)[half_i]
        emit(notes, frame=frame, voice=RH, onset=onset + (4 + half_i) * S16,
             dur=S16, pos=members[m2])
