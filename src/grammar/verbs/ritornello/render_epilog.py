"""The Epilog cell renderers: Y sigh chain, P paired ascent (+ echo), K+Z close.

Fixed cell order Y -> P (-> echoes) -> K+Z (bwv1054_grammar.md S2): Y's sighs
are displaced one 16th past the beat and resolve down by step (the sanctioned
appoggiatura class); P is stated bassless then answered in octave-leaped
parallel 10ths; the close bar climbs (K) and lands the terminal Z tonic ON
BEAT 3, with the elision tail-run in beats 3.5-4.75 -- inside this segment,
per the bar-accounting convention.
"""

from fractions import Fraction

from common.domain import Note
from grammar.emit import (
    Frame, HALF, LH, LH_TUTTI_TARGET, QUARTER, RH, RH_COMPASS,
    RH_TUTTI_TARGET, S8, S16, bar_onset, emit, octave_below, root_pos, slot_of,
)
from grammar.tables import cell_row, cell_rows

# The Y/P/K/Z cell tables live in data/grammars/ritornello/cells.yaml (A003); each
# contour's rationale is documented there with the data.
_Y_CELLS: tuple[tuple[int, ...], ...] = cell_rows("y_cells")
_Y_PICKUP: tuple[int, ...] = cell_row("y_pickup")
_Y_BASS: tuple[int, ...] = cell_row("y_bass")
_P_ASCENT: tuple[int, ...] = cell_row("p_ascent")
# The ANSWER restates the pairs an octave down (the witness's own echo
# device) -- and it breaks the >=13-note uniform interval chain the
# plagiarism gate would otherwise match against the witness's P+K string.
_P_ANSWER_DROP: int = 7
_K_CLIMBS: tuple[tuple[int, ...], ...] = cell_rows("k_climbs")
_Z_DESCENTS: tuple[int, ...] = cell_row("z_descents")
_TAIL_RUN: tuple[int, ...] = cell_row("tail_run")


def _upper_tonic(*, frame: Frame, onset: Fraction) -> int:
    slot = slot_of(frame=frame, onset=onset)
    return root_pos(frame=frame, slot=slot, target_midi=RH_TUTTI_TARGET + 5)


def _close_tonic(*, frame: Frame, bar_start: Fraction) -> int:
    """The close bar's landing anchor: the TONIC slot at beat 3 -- anchoring
    on the bar-start slot (the 6-4-5 walk's submediant) lands the Z on
    degree 6 over the tonic bass, a sixth instead of a close (Bob,
    2026-07-08)."""
    slot = slot_of(frame=frame, onset=bar_start + HALF)
    return root_pos(frame=frame, slot=slot, target_midi=RH_TUTTI_TARGET + 5)


def y_bar(notes: list[Note], *, frame: Frame, bar_index: int) -> None:
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    top: int = _upper_tonic(frame=frame, onset=onset)
    for slot16, off, dur16 in _Y_CELLS:
        emit(notes, frame=frame, voice=RH, onset=onset + slot16 * S16,
             dur=dur16 * S16, pos=top + off)
    for i, off in enumerate(_Y_PICKUP):
        emit(notes, frame=frame, voice=RH, onset=onset + (13 + i) * S16,
             dur=S16, pos=top + off)
    bass: int = root_pos(frame=frame, slot=slot_of(frame=frame, onset=onset),
                         target_midi=LH_TUTTI_TARGET + 5)
    for i, off in enumerate(_Y_BASS):
        emit(notes, frame=frame, voice=LH, onset=onset + i * S8, dur=S8,
             pos=bass + off)


def p_bar(notes: list[Note], *, frame: Frame, bar_index: int,
          echo: bool, degree_shift: int = 0) -> None:
    """P stated (beats 1-2, bassless), answered (beats 3-4, LH in 10ths below,
    octave-leaped). The echo variant restates it an octave down, thinned."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    drop: int = 7 if echo else 0
    # Base shift 1: the genre's OWN P instance climbs 4-5-6 into 7 -- the
    # 5-6-7-into-8 degrees are the witness's instance of the class (the
    # plagiarism gate's last melodic residue was exactly that string).
    tonic: int = _upper_tonic(frame=frame, onset=onset) - drop - 1 - degree_shift
    # The answer's octave drop only when its lowest note stays in compass.
    lowest_deg: int = min(_P_ASCENT)
    answer_drop: int = (
        _P_ANSWER_DROP
        if frame.pos_midi(tonic - 7 + lowest_deg - _P_ANSWER_DROP) >= RH_COMPASS[0]
        else 0
    )
    # The last pair of each statement merges into one 8th -- a breath at the
    # cell top that breaks the cycling paired-climb string the witness owns.
    for i, deg in enumerate(_P_ASCENT[:-2]):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=tonic - 7 + deg)
    emit(notes, frame=frame, voice=RH, onset=onset + 6 * S16, dur=S8,
         pos=tonic - 7 + _P_ASCENT[-1])
    for i, deg in enumerate(_P_ASCENT[:-2]):
        emit(notes, frame=frame, voice=RH, onset=onset + HALF + i * S16,
             dur=S16, pos=tonic - 7 + deg - answer_drop)
        lh: int = tonic - 16 + deg   # a 10th (2 + octave) below the statement
        emit(notes, frame=frame, voice=LH, onset=onset + HALF + i * S16,
             dur=S16, pos=lh if i % 2 == 0 else octave_below(frame=frame, pos=lh, voice=LH))
    emit(notes, frame=frame, voice=RH, onset=onset + HALF + 6 * S16, dur=S8,
         pos=tonic - 7 + _P_ASCENT[-1] - answer_drop)
    lh_last: int = tonic - 16 + _P_ASCENT[-1]
    emit(notes, frame=frame, voice=LH, onset=onset + HALF + 6 * S16, dur=S8,
         pos=lh_last)


def close_bar(notes: list[Note], *, frame: Frame, bar_index: int,
              tail_run: bool, summit: bool = False) -> None:
    """K climb, terminal Z landing the tonic quarter ON BEAT 3, the cadence
    walk in the LH, and (when the seam elides) the tail-run into the next
    unit's register during beats 3.5-4.75. `summit` lifts the close an octave
    (compass-capped) -- R5's rationed registral crown."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    top: int = _close_tonic(frame=frame, bar_start=onset)
    # The lifted close needs headroom for the Z descent's +2 opening, not
    # just the octave itself.
    if summit and frame.pos_midi(top + 7 + max(_Z_DESCENTS)) <= RH_COMPASS[1]:
        top += 7
    climb: tuple[int, ...] = _K_CLIMBS[frame.seg.params.cell_variant
                                       % len(_K_CLIMBS)]
    for i, off in enumerate(climb):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=top - 7 + off)
    for i, off in enumerate(_Z_DESCENTS):
        emit(notes, frame=frame, voice=RH, onset=onset + (4 + i) * S16,
             dur=S16, pos=top + off)
    emit(notes, frame=frame, voice=RH, onset=onset + HALF, dur=QUARTER, pos=top)
    if tail_run:
        for i, off in enumerate(_TAIL_RUN):
            emit(notes, frame=frame, voice=RH,
                 onset=onset + HALF + QUARTER + i * S16, dur=S16, pos=top + off)
    walk: tuple[tuple[Fraction, Fraction], ...] = (
        (Fraction(0), S8), (S8, S8), (QUARTER, QUARTER), (HALF, HALF),
    )
    for at, dur in walk:
        slot = slot_of(frame=frame, onset=onset + at)
        emit(notes, frame=frame, voice=LH, onset=onset + at, dur=dur,
             pos=root_pos(frame=frame, slot=slot, target_midi=LH_TUTTI_TARGET))
