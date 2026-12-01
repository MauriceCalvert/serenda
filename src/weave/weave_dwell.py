# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The dwell law: the held tone of the SUPPORTING voice (weaver_algorithm.md sec 2.4).

While two voices weave (an episode copy, a stretto), the third HOLDS. The held tone is a
scale tone consonant with the attacking dyad that does NOT double its bass (doubling the root
parallels the sequence's own step motion into consecutive octaves) -- a material tone (the weave's
old ban on free material was ruled erroneous 2026-10-04) -- and it sits where Bach's held inner
voice sits (tools/research/mine_sinfonia_dwell.py over the 15
keyboard Sinfonias, finding #0410):

- in the LANE on its own SIDE of the weaving pair (``support_side``): a hold of a dotted crotchet or
  longer starts under the upper voice in 129 of 129 cases and never under the bass, so a dwell
  BETWEEN the pair sounds from the lower voice's attack up to the upper voice's, no higher than its
  voice's planned apex (the ceiling its entries seat under) and inside its band. WHICH voice
  supports is `weave_support` (#0411): Bach rotates the role treble 30.1 / inner 47.5 / bass 22.4,
  so the same lane is read ABOVE the pair for a treble support and BELOW it for a bass one;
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

In a FOUR-part weave two parts move and TWO hold: ``dwell_pair`` draws the upper support as ``dwell_note`` does
and the lower against the attacks and that dwell, capped below it, a pitch class the chord lacks first -- the pair
fills the chord (the N=4 episode and stretto).

**At HOME first** (his R16; plan_execute.md S7.3.3). Where the holding part has a drawn home WINDOW
(`WeaveComplex.home_windows`), a lawful tone inside it is drawn before one outside, nearest ``prev`` within each: the
held tone is the one free register choice the weave makes per note, and the window is the part's own register (Bach's,
measured), so drawing it there keeps the lane, the reach and the gate. Measured on organ_trio F/1006: part 1's subject
entries sat at home (median 65, window 63-73) and its dwells, a quarter of its time, at 60, drawn nearest a low
previous note -- the body median left the window at 62.
"""
from collections.abc import Iterator
from fractions import Fraction
from functools import lru_cache
from typing import Literal

from common.constants import FULL_MIDI_RANGE
from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key)
from weave.weave_gate import clean_tier
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_parts import WeaveParts

Band = tuple[int, int]
# Where the supporting voice sits relative to the weaving pair, by the parts' vertical order
# (`WeaveComplex.parts`). "between" is the inner-voice dwell the law was measured on; the other two
# are the same law read from a treble or a bass support, which the support rotation
# (`weave_support`, #0411) makes reachable.
SupportSide = Literal["below", "between", "above"]
# Consonant interval classes above a sounding voice (semitones mod 12): unison, m3/M3, P5, m6/M6.
# P4 (5) and the tritone (6) are excluded, so a tone consonant with every sounding voice
# (the bass included) is a genuine chord tone, never a fourth against the bass.
_CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})
# Where a held tone may stand a FOURTH from a sounding pitch. "never" is the law above (N=3: the held voice usually
# sits on or under the pair). "over_bass" (a four-part weave; lane d's ruling, 2026-10-02 night) admits the perfect
# fourth against every sounding pitch except the LOWEST: a fourth is dissonant only over the bass -- every
# root-position four-part triad carries one between upper parts (C-G-C-E has G-C) -- so the supports may take the fifth.
Fourths = Literal["never", "over_bass"]
_FOURTH: int = 5
_POS_RANGE: tuple[int, int] = (0, 78)  # diatonic positions spanning the MIDI keyboard
# An octave: the widest move into a held inner tone in Bach's 15 sinfonias (303 holds, median a step).
_REACH_SEMITONES: int = 12
# A held tone stays CLEAR of the lines moving past it (W-4, lane d; Bob on fugue4: "the part holding long notes sits on,
# or a half-step from, the moving lines' turning notes"): no unison with any note sounding during the hold, no second
# (one or two semitones) against one longer than a passing semiquaver, which still passes it as Bach's lines pass his
# held voices.
_SECOND: int = 2
_PASSING_LONGEST: Fraction = Fraction(1, 16)


@lru_cache(maxsize=2048)
def _scale_pitches(key: str, band: Band) -> tuple[int, ...]:
    """The scale tones of ``key`` inside ``band`` (ascending; none when the band is empty)."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    out: list[int] = []
    for pos in range(_POS_RANGE[0], _POS_RANGE[1]):
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        if band[0] <= midi <= band[1]:
            out.append(midi)
    return tuple(sorted(set(out)))


def degree_of(key: str, midi: int) -> int:
    """The 1-based scale degree of a scale-tone ``midi`` in ``key`` (a dwell tone is a scale
    tone by construction)."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    pc: int = (midi - root_pc) % 12
    assert pc in scale, f"degree_of: MIDI {midi} (pc {pc}) is not a scale tone of {key}"
    return scale.index(pc) + 1


def support_side(*, support: int, weave_voices: tuple[int, int], parts: WeaveParts) -> SupportSide:
    """Where part ``support`` sits relative to the weaving pair, by the parts' vertical order
    (``parts``): ABOVE when it sounds above both weaving parts, BELOW when it sounds under both,
    BETWEEN otherwise."""
    assert support not in weave_voices, (
        f"the supporting voice {support} cannot also be weaving {weave_voices}")
    if all(parts.above(support, v) for v in weave_voices):
        return "above"
    if all(parts.above(v, support) for v in weave_voices):
        return "below"
    return "between"


def dwell_lane(*, band: Band, apex: int | None, upper: int, lower: int,
               side: SupportSide = "between") -> Band:
    """The dwell voice's lawful register for one copy, inside ``band`` and no higher than ``apex``
    (None: no register plan -- the certification tables and the demonstrations). ``side`` is where
    the holding voice sits relative to the weaving pair (``support_side``), and the lane is the
    same law read from each: BETWEEN the pair it runs from ``lower`` (the lower weaving voice's
    attack) up to ``upper`` (the upper's) -- the default, and the case #0410 measured; ABOVE the
    pair it runs from ``upper`` to the band's own ceiling; BELOW it from the band's floor up to
    ``lower``. Unison with the adjacent weaving voice is lawful in every case. EMPTY (low > high)
    when the pair, the band and the apex leave no room."""
    floor: int = {"between": lower, "above": upper, "below": band[0]}[side]
    roof: int = {"between": upper, "above": band[1], "below": lower}[side]
    ceiling: int = min(band[1], roof) if apex is None else min(band[1], roof, apex)
    return max(band[0], floor), ceiling


def consonant(midi: int, harmony: list[int], fourths: Fourths) -> bool:
    """Whether ``midi`` is consonant with every pitch of ``harmony`` under the ``fourths`` rule (``Fourths``): the
    lowest sounding pitch -- ``midi`` itself when it lies under the harmony -- never admits a fourth."""
    lowest: int = min(harmony + [midi])
    return all((abs(midi - h) % 12) in _CONSONANT  # lawcheck: L028 interval class between two MIDI pitches mod 12, one unit
               or (fourths == "over_bass" and abs(midi - h) % 12 == _FOURTH and lowest not in (midi, h))  # lawcheck: L028 interval class, one unit
               for h in harmony)


def within_dwell_reach(pitch: int, previous: int | None) -> bool:
    """Whether a support's first held tone is within reach of its own previous note."""
    return previous is None or abs(pitch - previous) <= _REACH_SEMITONES


def dwell_candidates(*, key: str, lane: Band, harmony: list[int], prev: int | None,
                     fourths: Fourths = "never", as_bass: bool = False, home: Band | None = None) -> list[int]:
    """The chord tones in ``lane`` consonant with the copy's ``harmony`` (its attacking pitches),
    not doubling the lowest harmony pitch class (the dwell law forbids the doubled root) -- unless the
    support is ``as_bass``, a planned stretto's support BELOW both subjects (plan_fidelity_spec.md S25): there
    it IS the bass, and the subjects' head is its root to stand on, the fourth still barred above it
    (``consonant`` reads the lowest pitch) -- and within
    an octave of ``prev`` -- the DWELL VOICE'S OWN PREVIOUS NOTE: the device's previous dwell, or,
    for a device's first copy, the voice's last sounding pitch on the surface before it (#0430).
    Ordered inside the part's *home* window first (module docstring; None: no drawn home), then nearest ``prev``
    (a stepwise connection), lowest first when there is none. Empty
    when the lane holds no lawful tone within reach. Passing clashes against the moving cells are
    left to the gate to excuse as neighbour/passing tones."""
    assert harmony, "dwell needs a sounding copy"
    bass_pc: int = min(harmony) % 12
    candidates: list[int] = [
        midi for midi in _scale_pitches(key, lane)
        if (as_bass or midi % 12 != bass_pc)  # lawcheck: L028 pitch-class arithmetic mod 12 (MIDI reduced to a pc / interval class), one unit
        and within_dwell_reach(midi, prev)
        and consonant(midi, harmony, fourths)]
    candidates.sort(key=lambda m: (home is not None and not home[0] <= m <= home[1],
                                   abs(m - prev) if prev is not None else 0, m))
    return candidates


def _home_groups(pitches: list[int], home: Band | None) -> tuple[list[int], ...]:
    """*pitches* inside the *home* window, then the rest, each in its given order (None: one group)."""
    if home is None:
        return (pitches,)
    return [m for m in pitches if home[0] <= m <= home[1]], [m for m in pitches if not home[0] <= m <= home[1]]


def lawful_holds(*, key: str, metre: tuple[int, int], surface: list[Placed], pitches: list[int], onset: Fraction,
                 duration: Fraction, voice: int, prov: str, home: Band | None = None) -> Iterator[Placed]:
    """Each of ``pitches`` held in ``voice`` that keeps ``surface`` hard-fault clean under unbounded ranges
    (counterpoint only: the lane owns the register), CHEAPEST first: inside the part's *home* window first, and in
    each group the strict-clean before the relaxed-only (``weave_gate.clean_tier``, plan_execute.md S7.3.4), each in
    its given order."""
    compass: dict[int, Band] = dict.fromkeys({p.voice for p in surface} | {voice}, FULL_MIDI_RANGE)
    for group in _home_groups(pitches, home):
        relaxed: list[Placed] = []
        for pitch in group:
            note: Placed = Placed(pitch=pitch, onset=onset, duration=duration, voice=voice,
                                  degree=degree_of(key, pitch), role="dwell", prov=prov, local_key=key)
            tier: int | None = clean_tier(notes=to_notes(surface_sorted(surface + [note]), key), metre=metre,
                                          compass=compass)
            if tier == 0:
                yield note
            elif tier is not None:
                relaxed.append(note)
        yield from relaxed


def dwell_note(
    *, key: str, metre: tuple[int, int], surface: list[Placed], lane: Band, harmony: list[int],
    prev: int | None, onset: Fraction, duration: Fraction, voice: int, prov: str, fourths: Fourths = "never",
    as_bass: bool = False, home: Band | None = None,
) -> Placed | None:
    """The first lawful dwell (``dwell_candidates``, at *home* first) that keeps ``surface`` hard-fault clean under
    unbounded ranges (counterpoint only: the lane owns the register), or None -- the REFUSAL of the
    device that needs it, never a copy emitted without its dwell."""
    return next(lawful_holds(key=key, metre=metre, surface=surface, onset=onset, duration=duration, voice=voice,
                             prov=prov, home=home, pitches=dwell_candidates(key=key, lane=lane, harmony=harmony,
                                                                            prev=prev, fourths=fourths,
                                                                            as_bass=as_bass, home=home)), None)


def held_clear(pitch: int, moving: list[Placed]) -> bool:
    """Whether a tone held at *pitch* stays clear of the *moving* notes sounding during its hold: no unison with any,
    no second against one longer than a passing semiquaver (W-4)."""
    return not any(p.pitch == pitch or (abs(p.pitch - pitch) <= _SECOND and p.duration > _PASSING_LONGEST)
                   for p in moving)


def dwell_pair(
    *, key: str, metre: tuple[int, int], surface: list[Placed], lanes: tuple[Band, Band], harmony: list[int],
    prevs: tuple[int | None, int | None], onset: Fraction, duration: Fraction, voices: tuple[int, int], prov: str,
    fourths: Fourths = "never", clear: bool = False, lower_as_bass: bool = False,
    homes: tuple[Band | None, Band | None] = (None, None),
) -> list[Placed] | None:
    """TWO supports holding at once -- a four-part weave, where two parts move and two hold. ``voices``, ``lanes``
    and ``prevs`` are (upper support, lower support) in the parts' vertical order; the result is [upper, lower].
    The upper is a dwell as ``dwell_note`` draws it; the lower is drawn against the attacks AND the upper dwell, in
    its lane capped BELOW the upper dwell (the pair never crosses nor unisons: a no-op when the lanes already separate, the
    supports on opposite sides of the moving pair), a pitch class the chord does not yet sound first, so the pair
    FILLS the chord. ``fourths`` is the fourth rule (``Fourths``; a four-part weave passes "over_bass"). Every lawful
    upper is tried before refusing. None when no pair holds -- the device's refusal,
    as ``dwell_note``'s. ``lower_as_bass``: the lower support lies below every moving line (a planned stretto's,
    S25), so it is drawn as the bass (``dwell_candidates``' ``as_bass``).

    With ``clear`` (the four-part march, lane d's W-4 for its episode dwells) both held tones also keep CLEAR of the
    notes moving past them (``held_clear``), and where no upper admits a clear lower the SECOND support rests: the
    result is [upper] alone, the first lawful clear upper. The first support keeps the dwell law's refusal: no clear
    upper is still None."""
    moving: list[Placed] = [p for p in surface if p.voice not in voices and p.onset < onset + duration
                            and p.off > onset] if clear else []
    alone: Placed | None = None
    for upper in lawful_holds(key=key, metre=metre, surface=surface, onset=onset, duration=duration,
                              voice=voices[0], prov=f"{prov}.0", home=homes[0], pitches=[m for m in dwell_candidates(
                             key=key, lane=lanes[0], harmony=harmony, prev=prevs[0], fourths=fourths, home=homes[0])
                             if held_clear(m, moving)]):
        alone = alone or upper
        chord: list[int] = harmony + [upper.pitch]
        sounding: set[int] = {h % 12 for h in chord}  # lawcheck: L028 pitch-class arithmetic mod 12, one unit
        lane: Band = (lanes[1][0], min(lanes[1][1], upper.pitch - 1))
        pitches: list[int] = sorted((m for m in dwell_candidates(key=key, lane=lane, harmony=chord, prev=prevs[1],
                                                                 fourths=fourths, as_bass=lower_as_bass,
                                                                 home=homes[1])
                                     if held_clear(m, moving)),
                                    key=lambda m: m % 12 in sounding)  # lawcheck: L028 pitch class, one unit
        lower: Placed | None = next(lawful_holds(key=key, metre=metre, surface=surface + [upper], onset=onset,
                                                 duration=duration, voice=voices[1], prov=f"{prov}.1", home=homes[1],
                                                 pitches=pitches), None)
        if lower is not None:
            return [upper, lower]
    return [alone] if clear and alone is not None else None
