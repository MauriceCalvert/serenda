# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""An interior cadence's CHORD SUPPORT on the woven path (``weave_stamp``): the parts a stamp leaves free carry its
chord, V then I, under the clausula's bass -- never the leading tone in two parts at once.
"""
from collections.abc import Callable, Sequence
from functools import partial
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from common.domain_realisation import STAMP_ROLE   # a stamp's own notes carry it (read by weave_rest_pass)
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_HARMONIC_ST, parse_key
from weave.weave_complex import WeaveComplex
from weave.weave_dwell import dwell_lane
from weave.weave_gate import gate_faults
from weave.weave_note import Placed, surface_sorted, to_notes

_PCS: int = 12
_THIRDS: tuple[int, int] = (3, 4)   # the minor and the major third over the tonic, in semitones


def _scale(key: str) -> list[int]:
    """The pitch classes of *key*'s scale, degree 1 first (the harmonic minor: its V keeps the leading tone)."""
    root_pc, mode = parse_key(key=key)
    steps: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_HARMONIC_ST
    return [(root_pc + st) % 12 for st in steps]  # lawcheck: L028 pitch-class arithmetic, one unit


def _triad(key: str, bass: int) -> list[int]:
    """The pitch classes of the triad on *bass*'s degree in *key*, root first."""
    pcs: list[int] = _scale(key)
    i: int = min(range(7), key=lambda j: (bass - pcs[j]) % 12)  # lawcheck: L028 pitch-class arithmetic, one unit
    return [pcs[(i + k) % 7] for k in (0, 2, 4)]  # lawcheck: L028 diatonic degree wrap, an identity


def _first_clean(*, cx: WeaveComplex, block: list[Placed], voice: int, key: str, pitches: list[int],
                 onset: Fraction, length: Callable[[int], Fraction]) -> Placed | None:
    """The first of *pitches*, held for *length* of it, that keeps *block* gate-clean, as *voice*'s support from
    *onset* (unbounded ranges: the lane owns the register), or None."""
    compass = dict.fromkeys({p.voice for p in block} | {voice}, FULL_MIDI_RANGE)
    scale: list[int] = _scale(key)
    for m in pitches:
        note = Placed(pitch=m, onset=onset, duration=length(m), voice=voice, degree=scale.index(m % 12) + 1,  # lawcheck: L028 pc
                      role="dwell", prov=f"stamp/{voice}", local_key=key)
        if not gate_faults(notes=to_notes(surface_sorted(block + [note]), key), metre=cx.metre, compass=compass):
            return note
    return None


def chord_support(*, cx: WeaveComplex, block: list[Placed], voice: int, key: str, prev: int | None) -> list[Placed]:
    """The free *voice*'s support under the stamp in *block*: over each note of its lowest part (the clausula's bass),
    a held tone of that note's TRIAD (`_triad`: the leading tone of V included) in its lane, never a unison with a
    sounding part, the chord's third first and then any tone it lacks, nearest *prev*, gate-clean -- a rest where none
    is (Bob: a dominant with "no D# at all ... hollow and modal, not a cadence", AR).

    Never the key's LEADING TONE in two parts at once (Bob, fugue4 Dm 3 bar 24: the support held V's third while the
    clausula's top reached it; Bach's four-voice WTC fugues double it in the bar before 4 of 48 authentic cadences): the
    support takes it only when no other part sounds it at the bass note's onset, and LEAVES it -- for the nearest other
    tone of the chord, gate-clean, else a rest -- where another part reaches it later in the span. Excluding it outright
    left V a bare fifth until the clausula's passing leading tone (Bob, C 1 bar 16: "it halts")."""
    bass_voice: int = max({p.voice for p in block if p.role == STAMP_ROLE}, key=cx.parts.order.index)
    leading: int = _scale(key)[6]
    out: list[Placed] = []
    basses = sorted((p for p in block if p.voice == bass_voice and p.role == STAMP_ROLE), key=lambda p: p.onset)
    for b in basses:
        sounding = [p for p in block + out if p.voice != voice and p.onset <= b.onset < p.off]
        reached: Fraction | None = min((p.onset for p in block + out if p.voice != voice and b.onset < p.onset < b.off
                                        and p.pitch % 12 == leading), default=None)  # lawcheck: L028 pc
        above = [p.pitch for p in sounding if cx.parts.above(p.voice, voice)]
        below = [p.pitch for p in sounding if cx.parts.above(voice, p.voice)]
        chord: list[int] = _triad(key, b.pitch)
        have: set[int] = {p.pitch % 12 for p in sounding}  # lawcheck: L028 pitch class, one unit
        lane = dwell_lane(band=cx.bands[voice], apex=None if cx.apex is None else cx.apex[voice],
                          upper=min(above, default=cx.bands[voice][1]), lower=max(below, default=cx.bands[voice][0]))
        struck: set[int] = {p.pitch for p in sounding}
        pitches = sorted((m for m in range(lane[0], lane[1] + 1) if m % 12 in chord and m not in struck  # lawcheck: L028 pc
                          and not (m % 12 == leading and leading in have)),  # lawcheck: L028 pc
                         key=lambda m: (m % 12 != chord[1] or chord[1] in have, m % 12 in have,  # lawcheck: L028 pc
                                        abs(m - prev) if prev is not None else 0))
        note = _first_clean(cx=cx, block=block + out, voice=voice, key=key, pitches=pitches, onset=b.onset,
                            length=partial(_span, bass=b, reached=reached, leading=leading))
        if note is None:
            continue
        out.append(note)
        if note.off < b.off:   # it left the leading tone the clausula reached: the nearest other tone of the chord
            others = sorted((m for m in pitches if m % 12 != leading), key=lambda m: abs(m - note.pitch))  # lawcheck: L028 pc
            out.extend(filter(None, [_first_clean(cx=cx, block=block + out, voice=voice, key=key, pitches=others,
                                                  onset=note.off, length=lambda _m: b.off - note.off)]))
        prev = out[-1].pitch
    return out


def _span(pitch: int, *, bass: Placed, reached: Fraction | None, leading: int) -> Fraction:
    """How long a support tone *pitch* holds over *bass*: its whole note, or -- the leading tone -- until another part
    *reached* it."""
    return reached - bass.onset if reached is not None and pitch % 12 == leading else bass.duration  # lawcheck: L028 pc


def thirdless_arrival(*, key: str, stamp_notes: Sequence[Placed], end: Fraction, heard: Sequence[Placed]
                      ) -> Fraction | None:
    """The ARRIVAL of an interior cadence whose resolution sounds no third of *key*'s tonic, else None: the arrival is
    the stamp bass's final pitch-class run (a re-struck tonic is one arrival); the resolution is everything *heard*
    sounding from it to the stamp's *end* (the stamp with the support the weave filled). His R7 (2026-10-05): a PAC's
    I keeps its third. The record reads this (`weave_record`); the cure is owed to `chord_support` (refusing a thirdless
    seating made the support drop its leading tone a leap into the third, a follow-on fault Bob named: plan_fidelity_spec.md S18)."""
    root: int = parse_key(key=key)[0]
    bass: int = min(stamp_notes, key=lambda p: p.pitch).voice
    basses: list[Placed] = sorted((p for p in heard if p.voice == bass and p.role == STAMP_ROLE), key=lambda p: p.onset)
    first: int = len(basses) - 1
    while first and basses[first - 1].pitch % _PCS == basses[-1].pitch % _PCS:  # lawcheck: L028 pitch class
        first -= 1
    arrival: Fraction = basses[first].onset
    thirds: set[int] = {(root + t) % _PCS for t in _THIRDS}  # lawcheck: L028 pitch-class arithmetic
    if any(p.pitch % _PCS in thirds for p in heard if p.onset < end and arrival < p.off):  # lawcheck: L028 pitch class
        return None
    return arrival
