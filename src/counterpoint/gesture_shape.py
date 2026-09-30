# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; work is in GRID CELLS (window.unit each)

"""Shape spin operations -- give a leap/triadic head range and direction (sg_engaging_subjects_solution.md
section 4.2 step 2). The counterparts to gesture_spin's small-motion operations (sequence, decorate): where
those restate or wiggle a head IN PLACE, these make the tail GO somewhere, so a shaped head does not
flatten into a wiggle. Both are currency-drawn (gesture_spin.Currency) and REGISTER-AWARE -- they arc
away from the compass boundary the incoming note is nearer, so the shape stays in compass for any head.

* `leap_fill` -- a leap (a 5th/6th/octave) answered by a stepwise run filling it back (BWV 775's cell):
  an arch. The scale/hammer-head operation (adds the range a stepwise head lacks).
* `arpeggio` -- a broken tonic triad, chord tones stepping out then arching back at the octave
  (F.arpeggio, chord tones 100%). The leap/triadic-head operation (develops the harmony it opened with).
"""
import random

from counterpoint.gesture_spin import Currency, Note

_LEAP_SIZES: tuple[int, ...] = (4, 5, 7)   # a diatonic 5th / 6th / octave: the frame-setting leap
_OCTAVE_PL: int = 7                         # a diatonic octave, in pitch levels


def leap_fill(start_pl: int, *, currency: Currency, budget_cells: int,
              rng: random.Random) -> list[Note]:
    """A leap (a 5th/6th/octave) answered by a stepwise run filling it back -- BWV 775's cell, an
    arch: the leap sets the range, the run gives directed motion. The leap goes AWAY from the compass
    boundary the incoming note is nearer -- up at or below the tonic, down above it -- so the arch
    stays in compass whatever the head's register; the run fills back in the opposite direction. Fills
    up to budget_cells; the first note IS the leap target, so it never repeats the incoming note."""
    up: bool = start_pl <= 0   # leap AWAY from the nearer compass boundary: up at or below the tonic
    leap: int = rng.choice(_LEAP_SIZES)
    first: int = start_pl + leap if up else start_pl - leap
    out: list[Note] = [(first, currency.next_cells())]
    used: int = out[0][1]
    while used < budget_cells:
        cells = currency.next_cells()
        if used + cells > budget_cells:
            break
        prev: int = out[-1][0]
        out.append((prev - 1 if up else prev + 1, cells))   # run back toward the start, opposite the leap
        used += cells
    return out


def arpeggio(start_pl: int, opening_degree: int, *, currency: Currency, budget_cells: int) -> list[Note]:
    """A broken tonic triad: chord tones (degrees 1/3/5) stepping from just past *start_pl* (so the
    first note never repeats the incoming one), arching back once it has spanned an octave --
    F.arpeggio (chord tones 100%, arch 61%). A range without a run. It arpeggiates AWAY from the
    compass boundary the incoming note is nearer -- up at or below the tonic, down above it -- so it
    stays in compass for any head. Fills up to budget_cells."""
    def is_chord_tone(pitch_level: int) -> bool:
        return (opening_degree - 1 + pitch_level) % 7 in (0, 2, 4)  # lawcheck: L028 diatonic-degree wrap (identity: is pl a tonic-triad degree {1,3,5}), the gesture_close idiom

    def next_chord_tone(pitch_level: int, step: int) -> int:
        pitch_level += step
        while not is_chord_tone(pitch_level):
            pitch_level += step
        return pitch_level

    step: int = 1 if start_pl <= 0 else -1
    pitch_level: int = next_chord_tone(start_pl, step)   # first chord tone past the incoming note
    out: list[Note] = []
    used: int = 0
    turned: bool = False
    while used < budget_cells:
        cells = currency.next_cells()
        if used + cells > budget_cells:
            break
        out.append((pitch_level, cells))
        used += cells
        if not turned and abs(pitch_level - start_pl) >= _OCTAVE_PL:   # spanned an octave -> arch back
            step, turned = -step, True
        pitch_level = next_chord_tone(pitch_level, step)
    return out
