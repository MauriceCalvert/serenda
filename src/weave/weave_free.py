# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The FREE part of a four-part weave: the support a three-line complex leaves to its fourth part (genre fugue4).

A three-line complex (the subject, CS1 and CS2 of the 4-4_1bar_bar_3v frame) sounding over four parts leaves one part
of every statement without a line (`weave_complex.FREE`). A fourth octave-invertible line cannot fill it without
emptying the harmony: every pair of a triple-invertible complex meets in thirds, sixths and octaves, so its strong
verticals sound two pitch classes, and a fourth such line could only double them. The free part COMPLETES the
harmony instead, as Bach's free voice does in a four-voice fugue: each half bar it holds the dwell law's tone
(`weave_dwell`) -- a scale tone consonant with every note sounding there that does not double the lowest one's pitch
class, so over a C-E dyad it is G, the chord's missing member. It reads the dwell law's FOUR-PART fourth rule
(`fourths="over_bass"`): a fourth between it and an upper part is lawful, a fourth over the bass never -- every
root-position four-part triad carries one (C-G-C-E), so without it the free part could not sound the fifth under an
octave. It sits in the lane on its own side of its sounding
neighbours, under its planned apex and inside its band, within an octave of its own previous note (#0430), and it is
gated against the block before it is kept. A tone held into the next half bar is TIED, never re-struck.

A held tone also keeps CLEAR of the lines moving past it (W-4; Bob on fugue4 C/1, harpsichord and recorders: "the part
holding long notes sits on, or a half-step from, the moving lines' turning notes"): no note of another part sounding
during the hold may meet it in unison, nor a second away at a quaver or longer. A passing semiquaver still passes a
held tone at a second, as Bach's lines pass his held voices.

Where no lawful, clear tone exists the part RESTS that half bar: the free part carries no device, so silence is its
lawful answer -- unlike a march or stretto dwell, whose absence refuses the device that needs it (weaver_algorithm.md
sec 9).
"""
from dataclasses import replace
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import WeaveComplex
from weave.weave_dwell import SupportSide, degree_of, dwell_candidates, dwell_lane, held_clear
from weave.weave_gate import gate_faults
from weave.weave_note import Placed, surface_sorted, to_notes



def _lane_ends(*, cx: WeaveComplex, voice: int, sounding: list[Placed]) -> tuple[int, int, SupportSide]:
    """(upper, lower, side) of the free *voice*'s lane among the *sounding* notes of the other parts, by the parts'
    vertical order (`cx.parts`): BETWEEN its nearest sounding neighbours above and below, ABOVE the highest note
    beneath it when nothing sounds above, BELOW the lowest note over it when nothing sounds beneath."""
    above: list[int] = [p.pitch for p in sounding if cx.parts.above(p.voice, voice)]
    below: list[int] = [p.pitch for p in sounding if cx.parts.above(voice, p.voice)]
    if above and below:
        return min(above), max(below), "between"
    if below:
        return max(below), max(below), "above"
    return min(above), min(above), "below"


def _held(*, cx: WeaveComplex, surface: list[Placed], pitches: list[int], onset: Fraction, duration: Fraction,
          voice: int, prov: str) -> Placed | None:
    """The first of *pitches* held in *voice* that keeps *surface* hard-fault clean under unbounded ranges (the lane
    owns the register), or None."""
    compass = dict.fromkeys({p.voice for p in surface} | {voice}, FULL_MIDI_RANGE)
    for pitch in pitches:
        note: Placed = Placed(pitch=pitch, onset=onset, duration=duration, voice=voice,
                              degree=degree_of(cx.key, pitch), role="dwell", prov=prov, local_key=cx.key)
        if not gate_faults(notes=to_notes(surface_sorted(surface + [note]), cx.key), metre=cx.metre, compass=compass):
            return note
    return None


# A struck SECOND: within a tone of a pitch another part is sounding (S38).
_RUB: int = 2


def struck_unisons(notes: list[Placed]) -> int:
    """How many of *notes* strike a pitch another part is sounding at that instant (Bob's "parts parked on each
    other"; Bach's four-voice WTC fugues: p50 1.5% of notes)."""
    return sum(any(m.voice != n.voice and m.pitch == n.pitch and m.onset <= n.onset < m.off for m in notes)
               for n in notes)


def struck_seconds(notes: list[Placed]) -> int:
    """How many of *notes* strike a semitone or a tone from a pitch another part is sounding at that instant -- the
    rub Bob hears between equal parts knotted in one register (BLOCKER where it lasts: trio sonata C 3 bars 15-18).
    Bach's three-part fugues strike 2.38% of their notes so, his sinfonias 3.33%; our weaves 4.2-4.7% (S38)."""
    return sum(any(m.voice != n.voice and 0 < abs(m.pitch - n.pitch) <= _RUB and m.onset <= n.onset < m.off
                   for m in notes) for n in notes)


def collision_cost(notes: list[Placed]) -> tuple[int, int]:
    """A block's COLLISION cost, compared lexicographically: its struck unisons, then its struck seconds (S38; a cost
    the search ranks, ruling (b) 2026-10-07, never a veto)."""
    return struck_unisons(notes), struck_seconds(notes)


def fewest_collisions_first(cx: WeaveComplex, candidates: list) -> list:
    """*candidates* -- tuples whose LAST item is the block of notes -- cheapest COLLISION cost first
    (``collision_cost``), ties in their given order. W-9 ranked the four-voice fugue's by struck unisons; every weave
    since plan_fidelity_spec.md S37 (our three-part weaves struck unisons at 2-3x Bach's rate), struck seconds as the
    tie-break since S38. *cx* is kept for the call's shape."""
    return sorted(candidates, key=lambda c: collision_cost(c[-1]))


def free_support(*, cx: WeaveComplex, block: list[Placed], voice: int, onset: Fraction, span: Fraction,
                 prev: int | None, prov: str) -> list[Placed]:
    """The free *voice*'s support under *block* from *onset* for *span*: one dwell-law tone per half bar (module
    docstring), tied when the next half bar keeps it, a rest where no lawful tone exists or nothing else sounds.
    *prev* is the voice's last sounding pitch before the block (None: the lane's own order)."""
    half: Fraction = Fraction(cx.metre[0], cx.metre[1]) / 2
    apex: int | None = None if cx.apex is None else cx.apex[voice]
    out: list[Placed] = []
    at: Fraction = onset
    while at < onset + span:
        length: Fraction = min(half, onset + span - at)
        sounding: list[Placed] = [p for p in block if p.voice != voice and p.onset <= at < p.off]
        if sounding:
            upper, lower, side = _lane_ends(cx=cx, voice=voice, sounding=sounding)
            moving: list[Placed] = [p for p in block if p.voice != voice and p.onset < at + length and p.off > at]
            lawful: list[int] = dwell_candidates(
                key=cx.key, harmony=[p.pitch for p in sounding], prev=prev, fourths="over_bass",
                lane=dwell_lane(band=cx.bands[voice], apex=apex, upper=upper, lower=lower, side=side))
            note: Placed | None = _held(cx=cx, surface=block + out, onset=at, duration=length, voice=voice,
                                        prov=f"{prov}/free", pitches=[m for m in lawful if held_clear(m, moving)])
            if note is not None and out and out[-1].off == at and out[-1].pitch == note.pitch:
                out[-1] = replace(out[-1], duration=out[-1].duration + length)
            elif note is not None:
                out.append(note)
            prev = prev if note is None else note.pitch
        at += length
    return out
