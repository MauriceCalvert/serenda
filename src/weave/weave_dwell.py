# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The dwell law: a support voice's held tone during an episode (design nvoice_weave_realizer sec 3).

While two voices weave a sequence copy, the third HOLDS. The held tone must be a chord tone of the
sounding copy that is NOT the copy's bass root doubled (doubling the root parallels the sequence's
own step motion into consecutive octaves); prefer the third or fifth, connected to the previous
dwell by step or small leap, seated in the support voice's band. This is a material tone -- a
scale tone consonant with everything sounding -- never free fill.
"""
from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key)

Band = tuple[int, int]
# Consonant interval classes above a sounding voice (semitones mod 12): unison, m3/M3, P5, m6/M6.
# P4 (5) and the tritone (6) are excluded, so a tone consonant with every sounding voice
# (the bass included) is a genuine chord tone, never a fourth against the bass.
_CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})
_POS_RANGE: tuple[int, int] = (0, 78)  # diatonic positions spanning the MIDI keyboard


def _scale_pitches(key: str, band: Band) -> list[int]:
    """The scale tones of ``key`` inside ``band`` (ascending)."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    out: list[int] = []
    for pos in range(_POS_RANGE[0], _POS_RANGE[1]):
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        if band[0] <= midi <= band[1]:
            out.append(midi)
    return sorted(set(out))


def degree_of(key: str, midi: int) -> int:
    """The 1-based scale degree of a scale-tone ``midi`` in ``key`` (a dwell tone is a scale
    tone by construction)."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    pc: int = (midi - root_pc) % 12
    assert pc in scale, f"degree_of: MIDI {midi} (pc {pc}) is not a scale tone of {key}"
    return scale.index(pc) + 1


def dwell_candidates(*, key: str, band: Band, harmony: list[int], prev: int | None) -> list[int]:
    """The chord tones in ``band`` consonant with the copy's ``harmony`` (its downbeat pitches)
    and not doubling the lowest harmony pitch class (the dwell law forbids the doubled root),
    ordered nearest ``prev`` first (a stepwise connection). Passing clashes against the moving
    cells are left to the gate to excuse as neighbour/passing tones; the caller gates each
    candidate against the assembling surface and takes the first clean one."""
    assert harmony, "dwell needs a sounding copy"
    bass_pc: int = min(harmony) % 12
    candidates: list[int] = [
        midi for midi in _scale_pitches(key, band)
        if midi % 12 != bass_pc  # lawcheck: L028 pitch-class arithmetic mod 12 (MIDI reduced to a pc / interval class), one unit
        and all((abs(midi - h) % 12) in _CONSONANT for h in harmony)]  # lawcheck: L028 interval class between two MIDI pitches mod 12, one unit
    candidates.sort(key=lambda m: (abs(m - prev) if prev is not None else 0, m))
    return candidates
