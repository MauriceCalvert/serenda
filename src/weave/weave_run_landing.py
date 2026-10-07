# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The LANDING: an episode's last bar in the run parts (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.4, S8.13.9
R2, S8.13.12).

The landing THINS (his ruling 2026-10-07, S8.13.17): ONE run part rests through it (Bach .25-.48) -- the next entry's
part first where it is a run part, the other choice after -- and the other LANDS: its last run's first-beat cell on
beat 1 at the landing's level and on beats 2 and 3 a diatonic step further each in the run's own direction (a
beat-unit sequence, Bach's fragmentation), then a crotchet APPROACH tone on beat 4 -- a planned chord tone reached by
step or a consonant leap, left to the part's aim by step or a consonant leap within a sixth; a raised pitch class it
holds resolves up a semitone to its aim, or the tone is refused (never a parked half note: Bob's "every phrase ends
with the same formula"). A lander that states the next entry keeps its idiom's rest: its last beat (`beat`); under a
whole-bar rest (`bar`, `episode`) it cannot land. The landing is SCORED against the runs before it AND the next span's
first bar (S8.13.18): a HARD fault refuses it; each beat off the harmony and each checker warning costs; each note
under ROOM is a preference breach.
"""
from collections.abc import Iterator
from fractions import Fraction

from theory.grid_harmony import degree_of_pc
from weave.weave_note import Placed
from weave.weave_run_admit import harmony_breaches, room_breaches
from weave.weave_run_place import heard, seated
from weave.weave_run_runs import Run
from weave.weave_run_window import bar_halves, window_lines
from weave.weave_walk_faults import any_hard, cost_of
from weave.weave_walk_frame import Frame

Landing = tuple[list[Placed], tuple[int, int]]      # the lander's notes and the landing's score (cost, preferences)

_CELLS: int = 3                 # the first-beat cell sequenced over three beats
_STEP_MAX: int = 2
_LEAPS: frozenset[int] = frozenset({3, 4, 5, 7, 8, 9, 12})     # the consonant leaps, semitones
_SIXTH: int = 9
_OCTAVE: int = 12
_WHOLE_BAR_RESTS: frozenset[str] = frozenset({"bar", "episode"})


def _approach(fr: Frame, part: int, last: int, t: Fraction) -> list[Placed]:
    """The approach tones on beat 4, ranked: by step, then the smallest consonant leap, lower first."""
    slot = fr.slot(t)
    lo, hi = fr.cx.compass[part]
    aim: int | None = fr.aim.get(part)
    out: list[tuple[int, int]] = []
    for pitch in range(max(lo, last - _OCTAVE), min(hi, last + _OCTAVE) + 1):
        move: int = abs(pitch - last)
        if pitch % 12 not in slot.chord_pcs or not (0 < move <= _STEP_MAX or move in _LEAPS):  # lawcheck: L028 a pitch class
            continue
        if aim is not None and not (0 < abs(aim - pitch) <= _STEP_MAX or abs(aim - pitch) in _LEAPS
                                    and abs(aim - pitch) <= _SIXTH):
            continue
        if (pitch - 1) % 12 in slot.raised_natural_pcs and (aim is None or aim - pitch != 1):  # lawcheck: L028 the natural below a raised pitch class
            continue
        out.append(((0 if move <= _STEP_MAX else move), pitch))
    return [Placed(pitch=p, onset=t, duration=fr.beat, voice=part, degree=degree_of_pc(pc=p % 12, key=fr.cx.key),  # lawcheck: L028 a pitch class
                   role="landing", prov="land.tone", local_key=fr.cx.key) for _m, p in sorted(out)]


def _options(fr: Frame, last: Run, uppers: list[Placed], i: int, part: int) -> list[list[Placed]]:
    """Part *part*'s landing candidates as the LANDER (run line *i* of the last run); none where the idiom rests the
    next entry's part through the whole bar."""
    if part == fr.entering and fr.rest_mode in _WHOLE_BAR_RESTS:
        return []
    ks, k_run = bar_halves(fr, fr.ep.bars - 1), bar_halves(fr, last.bar)
    t0: Fraction = fr.halves[ks[0]]
    direction: int = -1 if fr.offsets[k_run[-1]] - fr.offsets[k_run[0]] <= 0 else 1
    level: int = last.spec.level + fr.offsets[ks[0]] - fr.offsets[k_run[0]]
    prev: int = max((p for p in uppers if p.voice == part), key=lambda p: p.onset).pitch
    beats = [(t0 + j * fr.beat, level + j * direction) for j in range(_CELLS)]
    shrink = seated(fr, window_lines(fr, last.spec, fr.beat)[i], part, beats, prev, "land")
    if part == fr.entering:         # the `beat` rest: its last beat is the idiom's rest before its own entry
        return shrink
    return [notes + [tone] for notes in shrink for tone in _approach(fr, part, notes[-1].pitch, t0 + _CELLS * fr.beat)]


def _landers(fr: Frame) -> list[tuple[int, int]]:
    """(line index, part) of the LANDER, in order: the run part other than the next entry's first (that one rests
    before its entry anyway), then the other choice."""
    order: list[tuple[int, int]] = list(enumerate(fr.run_parts))
    return sorted(order, key=lambda ip: ip[1] == fr.entering)


def _scored(fr: Frame, t0: Fraction, uppers: list[Placed], placed: list[Placed], notes: list,
            breaches: tuple[int, int]) -> Iterator[Landing]:
    faults = fr.reader.added([n for n in notes if n.onset >= t0],
                             list(fr.before) + list(fr.after) + [n for n in notes if n.onset < t0])
    if not any_hard(faults):
        yield placed, (breaches[0] + cost_of(faults), breaches[1])


def landings(fr: Frame, last: Run, uppers: list[Placed]) -> Iterator[Landing]:
    """The THINNED landings after the runs *uppers* -- one run part rests, the other lands -- each with its score
    (module docstring), in the search's order: those breaking no harmony and no room at once, the others after by
    (harmony breaches, room breaches)."""
    t0: Fraction = fr.halves[bar_halves(fr, fr.ep.bars - 1)[0]]
    deferred: list[tuple[tuple[int, int], int, list[Placed], list]] = []
    for i, part in _landers(fr):
        for placed in _options(fr, last, uppers, i, part):
            notes = heard(fr, uppers + placed)
            breaches = (harmony_breaches(fr, notes, t0, fr.end), room_breaches(fr, [n for n in notes if n.onset >= t0]))
            if breaches != (0, 0):
                deferred.append((breaches, len(deferred), placed, notes))
                continue
            yield from _scored(fr, t0, uppers, placed, notes, breaches)
    for breaches, _n, placed, notes in sorted(deferred, key=lambda d: d[:2]):
        yield from _scored(fr, t0, uppers, placed, notes, breaches)
