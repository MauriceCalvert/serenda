# Duration convention: whole-note units

"""What an entry SOUNDS, and the four questions the harmonic planner asks of it (#0462): is a note licensed
by a candidate chord, is an unlicensed chromatic a semitone figure, how much sounding duration does a chord
cover, and what pitch class is the BASS playing as the window opens (#0467). Split from
harmonic_planner_windows (M008)."""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import FIGURAL_CHROMATIC_MAX_DURATION
from common.domain import HarmonicSlot
from theory.grid_harmony import natural_scale_pcs
from theory.grid_harmony_warrant import pitch_is_licit

_SEMITONE: int = 1
_PCS: int = 12


@dataclass(frozen=True)
class SoundingNote:
    """One note an entry sounds before the grid spells it: its voice, onset, length and pitch (with the
    line's own accidentals)."""
    voice:    int
    onset:    Fraction
    duration: Fraction
    pitch:    int


def warrants(
    *, slot: HarmonicSlot, key: str, sounding: tuple[SoundingNote, ...], in_window: list[SoundingNote],
    start: Fraction,
) -> bool:
    """Every note with its onset in the window is licensed by *slot* or is a semitone figure."""
    for note in in_window:
        if note.onset < start or pitch_is_licit(pitch=note.pitch, slot=slot):
            continue
        if not _figural(note=note, key=key, sounding=sounding):
            return False
    return True


def _figural(*, note: SoundingNote, key: str, sounding: tuple[SoundingNote, ...]) -> bool:
    """A brief chromatic stepping a semitone to (or from) a diatonic neighbour in its own line -- the
    checker's figural warrant, whose licit neighbour is here the diatonic one: a neighbour's own slot is
    not chosen yet, and a diatonic pitch is licit under every chord of the key."""
    if note.duration > FIGURAL_CHROMATIC_MAX_DURATION:
        return False
    line: list[SoundingNote] = sorted((n for n in sounding if n.voice == note.voice), key=lambda n: n.onset)
    i: int = line.index(note)
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    neighbours: list[SoundingNote] = [line[j] for j in (i - 1, i + 1) if 0 <= j < len(line)]
    # This stream contains entries but omits the episodes and cadences between them.
    # A note across such a gap cannot witness an immediate semitone neighbour.
    return any(
        (n.onset + n.duration == note.onset or note.onset + note.duration == n.onset)
        and abs(n.pitch - note.pitch) == _SEMITONE and n.pitch % _PCS in scale
        for n in neighbours
    )


def cover(*, slot: HarmonicSlot, notes: list[SoundingNote], start: Fraction, end: Fraction) -> Fraction:
    """The sounding duration inside the window whose pitch is a tone of *slot*'s chord."""
    return sum((min(end, n.onset + n.duration) - max(start, n.onset)
                for n in notes if n.pitch % _PCS in slot.chord_pcs), Fraction(0))


def bass_pc(*, notes: list[SoundingNote], start: Fraction) -> int:
    """The pitch class the BASS is playing as the window OPENS: the lowest note sounding at *start*,
    or -- when the window opens in a rest -- the lowest note of its first onset group.

    One expression covers both cases: a note already sounding at *start* has effective start
    *start*, which is the earliest a note in the window can have, so the minimum picks the opening
    group either way. The corpus interpreter reads Bach's bass by exactly this rule
    (`corpus.tools.canonical.interpret_windows.bass_at`); the two layers share the DEFINITION, not
    the code -- that one reads the DB's notes, this one reads a planned line."""
    assert notes, "bass_pc over a window no line sounds in -- the caller answers a silent window itself"
    opening: Fraction = min(max(start, n.onset) for n in notes)
    return min(n.pitch for n in notes if max(start, n.onset) == opening) % _PCS
