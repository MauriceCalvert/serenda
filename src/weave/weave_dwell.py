# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The dwell law: the held tone of the voice between two weaving voices (weaver_algorithm.md sec 2.4).

While two voices weave (an episode copy, a stretto), the voice between them HOLDS. The held tone is a
scale tone consonant with the attacking dyad that does NOT double its bass (doubling the root
parallels the sequence's own step motion into consecutive octaves) -- a material tone, never free
fill -- and it sits where Bach's held inner voice sits (tools/mine_sinfonia_dwell.py over the 15
keyboard Sinfonias, finding #0410):

- in the LANE between the weaving pair: a hold of a dotted crotchet or longer starts under the upper
  voice in 129 of 129 cases and never under the bass, so a dwell sounds from the lower voice's attack
  up to the upper voice's, no higher than its voice's planned apex (the ceiling its entries seat
  under) and inside its band;
- within REACH of its line: Bach moves into a held tone by at most an octave (303 holds, median a
  step), so consecutive dwells of one device lie within an octave of each other AND a device's
  FIRST dwell lies within an octave of the voice's own last sounding pitch, drawn nearest it
  (``prev``; operator ruling on finding #0430, 2026-09-21: MOVE THE HELD NOTES -- the middle voice
  holds near its OWN line's register, which Bach's inner voice does in 302 of 302 approaches, not
  at the bottom of its lane next to the bass). ``prev`` is None only where no surface precedes the
  dwell -- the certified tables and the demonstrations -- and the lane's lowest-first order stands
  there.

``dwell_note`` returns the first lawful tone that keeps the surface gate-clean, or None. None is a
REFUSAL: the device that needs the dwell (a march model, a stretto delay) is not certified there, and
its caller never emits the copy without its middle voice -- a rest the gate named is the silent
fallback the weave forbids (weaver_algorithm.md sec 9).
"""
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key)
from weave.weave_gate import gate_faults
from weave.weave_note import Placed, surface_sorted, to_notes

Band = tuple[int, int]
# Consonant interval classes above a sounding voice (semitones mod 12): unison, m3/M3, P5, m6/M6.
# P4 (5) and the tritone (6) are excluded, so a tone consonant with every sounding voice
# (the bass included) is a genuine chord tone, never a fourth against the bass.
_CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})
_POS_RANGE: tuple[int, int] = (0, 78)  # diatonic positions spanning the MIDI keyboard
# An octave: the widest move into a held inner tone in Bach's 15 sinfonias (303 holds, median a step).
_REACH_SEMITONES: int = 12


def _scale_pitches(key: str, band: Band) -> list[int]:
    """The scale tones of ``key`` inside ``band`` (ascending; none when the band is empty)."""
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


def dwell_lane(*, band: Band, apex: int | None, upper: int, lower: int) -> Band:
    """The dwell voice's lawful register for one copy: from ``lower`` (the lower weaving voice's
    attack) up to ``upper`` (the upper weaving voice's), inside ``band``, and no higher than
    ``apex`` (None: no register plan -- the certification tables and the demonstrations). Unison
    with either voice is lawful. EMPTY (low > high) when the pair leaves no room between them."""
    ceiling: int = min(band[1], upper) if apex is None else min(band[1], upper, apex)
    return max(band[0], lower), ceiling


def dwell_candidates(*, key: str, lane: Band, harmony: list[int], prev: int | None) -> list[int]:
    """The chord tones in ``lane`` consonant with the copy's ``harmony`` (its attacking pitches),
    not doubling the lowest harmony pitch class (the dwell law forbids the doubled root), and within
    an octave of ``prev`` -- the DWELL VOICE'S OWN PREVIOUS NOTE: the device's previous dwell, or,
    for a device's first copy, the voice's last sounding pitch on the surface before it (#0430).
    Ordered nearest ``prev`` first (a stepwise connection), lowest first when there is none. Empty
    when the lane holds no lawful tone within reach. Passing clashes against the moving cells are
    left to the gate to excuse as neighbour/passing tones."""
    assert harmony, "dwell needs a sounding copy"
    bass_pc: int = min(harmony) % 12
    candidates: list[int] = [
        midi for midi in _scale_pitches(key, lane)
        if midi % 12 != bass_pc  # lawcheck: L028 pitch-class arithmetic mod 12 (MIDI reduced to a pc / interval class), one unit
        and (prev is None or abs(midi - prev) <= _REACH_SEMITONES)
        and all((abs(midi - h) % 12) in _CONSONANT for h in harmony)]  # lawcheck: L028 interval class between two MIDI pitches mod 12, one unit
    candidates.sort(key=lambda m: (abs(m - prev) if prev is not None else 0, m))
    return candidates


def dwell_note(
    *, key: str, metre: tuple[int, int], surface: list[Placed], lane: Band, harmony: list[int],
    prev: int | None, onset: Fraction, duration: Fraction, voice: int, prov: str,
) -> Placed | None:
    """The first lawful dwell (``dwell_candidates``) that keeps ``surface`` hard-fault clean under
    unbounded ranges (counterpoint only: the lane owns the register), or None -- the REFUSAL of the
    device that needs it, never a copy emitted without its dwell."""
    compass: dict[int, Band] = dict.fromkeys({p.voice for p in surface} | {voice}, FULL_MIDI_RANGE)
    for pitch in dwell_candidates(key=key, lane=lane, harmony=harmony, prev=prev):
        note: Placed = Placed(pitch=pitch, onset=onset, duration=duration, voice=voice,
                              degree=degree_of(key, pitch), role="dwell", prov=prov,
                              local_key=key)
        if not gate_faults(notes=to_notes(surface_sorted(surface + [note]), key), metre=metre,
                           compass=compass):
            return note
    return None
