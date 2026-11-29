"""The plain rows the countersubject-figure mine reads and the records it builds.

Split from the mine for the M008 cap: `extract_countersubject_streams` (a movement's rows ->
timed, spelled voices), `extract_countersubject` (the window), `extract_countersubject_tables`
(the per-beat tables), `extract_countersubject_motion` (the line tables) and
`extract_countersubject_io` (the corpus reader and the YAML emitter). The records live here
because every one of those imports them. See `extract_countersubject` for the population.
"""
from __future__ import annotations

import math
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from fractions import Fraction

# One octave in semitones: the diatonic spelling, the interval class and the octave-leap test
# all read it, across three modules of this mine.
OCTAVE_SEMITONES: int = 12
# The largest move that is a STEP, in semitones (1-2 step, 0 repeat, >= 3 leap). Motion KIND is
# decided in semitones because sharp spelling puts a flat-side tone on the letter below
# (B-flat is A#), so letters misread Bb-A as 0 and Bb-C as 2.
STEP_MAX_SEMITONES: int = 2
# Beat 3 of a four-beat bar is strong beside beat 1 (0-based beat index 2).
_FOUR_BEAT_BAR: int = 4
_MID_BAR_BEAT: int = 2


@dataclass(frozen=True)
class CsMovementRow:
    """One movement's header as the corpus states it."""
    label: str                  # 'BWV 846 fugue'
    time_num: int | None
    time_den: int | None
    origin_tick: int            # the bar-1 downbeat
    ppq: int
    key_label: str | None       # tMovement.key where stated, else the catalogue tWork.work_key
    metre_changes: int          # tMovementMetre rows


@dataclass(frozen=True)
class CsNoteRow:
    """One non-junk note: its actuator's MIDI ordinal, its pitch, ticks and the DB's Duration."""
    ordinal: int
    midi: int
    onset_tick: int
    release_tick: int | None
    duration: float | None      # whole notes: the inter-onset interval, or a shorter notated value
    duration_doubt: int         # 1 = that interval is truncated under a held gate


@dataclass(frozen=True)
class CsNote:
    """A timed, spelled note."""
    onset: Fraction             # whole notes from the bar-1 downbeat
    end: Fraction               # sounding end
    midi: int
    pos: int                    # diatonic position, sharp spelling, after transposing to C / Am


@dataclass(frozen=True)
class CsLine:
    """One voice reduced to one note per onset, in onset order."""
    notes: tuple[CsNote, ...]
    onsets: tuple[Fraction, ...]

    def sounding(self, at: Fraction) -> CsNote | None:
        """The note sounding at `at`, attacked there or held over it; None in a rest."""
        i: int = bisect_right(self.onsets, at) - 1
        return self.notes[i] if i >= 0 and self.notes[i].end > at else None

    def between(self, lo: Fraction, hi: Fraction) -> tuple[CsNote, ...]:
        """The notes attacked in [lo, hi)."""
        return self.notes[bisect_left(self.onsets, lo):bisect_left(self.onsets, hi)]


@dataclass(frozen=True)
class CsWindow:
    """One used movement: voice A's line (the countersubject) against voice B's (the answer)
    over [tb, t1). Both lines hold only notes attacked before t1, the only ones a table reads."""
    label: str
    metre: tuple[int, int]      # (time_num, time_den)
    beat: Fraction              # 3/den in a compound metre, else 1/den
    bar: Fraction
    beats_per_bar: int
    tb: Fraction                # the answer's first onset
    t1: Fraction                # tb + L, exclusive
    cs_line: CsLine
    ans_line: CsLine

    @property
    def cs(self) -> tuple[CsNote, ...]:
        """The countersubject's attacks inside the window."""
        return self.cs_line.between(self.tb, self.t1)

    def whole_beats(self) -> list[Fraction]:
        """Starts of the beats, aligned on bar lines, lying WHOLLY inside the window."""
        first: Fraction = math.ceil(self.tb / self.beat) * self.beat
        return [first + i * self.beat for i in range((self.t1 - first) // self.beat)]

    def is_strong(self, at: Fraction) -> bool:
        """Beat 1, or beat 3 of a four-beat bar."""
        in_bar: Fraction = at % self.bar
        if in_bar % self.beat != 0:
            return False
        beat_no: int = in_bar // self.beat
        return beat_no == 0 or (self.beats_per_bar == _FOUR_BEAT_BAR and beat_no == _MID_BAR_BEAT)


@dataclass(frozen=True)
class CsCensus:
    """The population as read: movements queried, the used windows, skips counted by reason."""
    movements: int
    windows: tuple[CsWindow, ...]
    skipped: dict[str, int]


@dataclass(frozen=True)
class CsTables:
    """Every table the YAML carries (key meanings: data/mined/_corpus/_readme.md)."""
    beat_attacks: tuple[tuple[int, ...], ...]      # [answer bucket][countersubject bucket]
    beat_patterns: dict[int, dict[str, int]]       # k -> struck 16th slots -> beats
    figures_by_attacks: dict[int, dict[str, int]]  # countersubject bucket -> figure -> beats
    strong_attack_verticals: dict[str, int]
    skeleton_moves: dict[str, int]
    skeleton_turns: dict[str, int]
    note_moves: dict[str, int]
    note_turns: dict[str, int]
    leap_sizes: dict[int, int]                     # diatonic steps (2 = a third) -> leaps
    beats: int                                     # every whole beat of every used window
    beats_crotchet: int                            # those the three per-beat tables are taken over
    beats_by_beat_width: dict[int, int]            # beat width in 16th slots -> whole beats
    excluded: dict[str, int]
    # The three per-beat tables over the COMPOUND (dotted-crotchet, six 16th slots) beat, mined on its own.
    compound_beat_attacks: tuple[tuple[int, ...], ...]
    compound_beat_patterns: dict[int, dict[str, int]]
    compound_figures_by_attacks: dict[int, dict[str, int]]
    beats_compound: int
    excluded_compound: dict[str, int]
