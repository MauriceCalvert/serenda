"""SHADOWING priced on the countersubject solve: one line landing on the other's note.

A shadow is a cell where either voice of the pair ATTACKS while the pair sounds the octave class (unison or octave,
any register, `Verticals.icls == 0`): the countersubject arriving on the subject's own pitch, or the subject arriving
on the countersubject's. Bob refused the fugue4 pieces for exactly this, at any metric position: "the countersubject
hits the subject's 4th and 8th notes at the octave or unison"; "every full entry of the subject with countersubject 2
lands on a hollow octave" (lane C, 2026-10-03).

PRICED, never forbidden: octave invertibility needs the octave class, so the library solve minimises shadows
lexicographically after the metric class (`solve_class.solve_lexicographic`), keeping today's countersubject where no
draw shadows less. Measured basis: J. S. Bach's inventions and sinfonias (BWV 772-801, 4/4 movements, every pair of
lines, active bars) shadow 1.09 times per bar, none in 38% of bars; the committed 1-bar frame's subject x CS1 shadowed
1.69 times per bar, none in 17%.
"""

from ortools.sat.python import cp_model

from common.constants import DIATONIC_DEGREE_COUNT
from common.domain import GeneratedSubjectPair
from common.constants_piece import PIECE_OCTAVE_CLASS, PIECE_OCTAVE_SEMITONES
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals


def shadow_terms(*, gm: GridModel, vt: Verticals, hi: int, lo: int, tag: str) -> list[cp_model.IntVar]:
    """One reified bool per cell of the pair (*hi*, *lo*, whose verticals are *vt*): an attack of either voice on the
    octave class."""
    m: cp_model.CpModel = gm.model
    out: list[cp_model.IntVar] = []
    for c in range(gm.n_cells):
        octave: cp_model.IntVar = m.new_bool_var(f"shoct_{tag}_{c}")
        m.add(vt.icls[c] == PIECE_OCTAVE_CLASS).only_enforce_if(octave)
        m.add(vt.icls[c] != PIECE_OCTAVE_CLASS).only_enforce_if(octave.negated())
        struck: cp_model.IntVar = m.new_bool_var(f"shatk_{tag}_{c}")
        m.add_max_equality(struck, [gm.attack[hi][c], gm.attack[lo][c]])
        shadow: cp_model.IntVar = m.new_bool_var(f"shadow_{tag}_{c}")
        m.add_bool_and([octave, struck]).only_enforce_if(shadow)
        m.add_bool_or([octave.negated(), struck.negated()]).only_enforce_if(shadow.negated())
        out.append(shadow)
    return out


def _positions(degrees: list[int], levels: list[int], durations: list) -> dict:
    """Onset -> diatonic position of one line of a library row (first degree's position + pitch level)."""
    out: dict = {}
    at = 0
    for level, duration in zip(levels, durations):
        out[at] = degrees[0] - 1 + level
        at += duration
    return out


def line_shadows(upper: tuple[list[int], list[int], list], lower: tuple[list[int], list[int], list]) -> int:
    """The shadows between two lines given as (degrees, pitch levels, durations): the merged onsets (each an attack of
    either line) at which they sound the octave class, read diatonically -- the frame-level reading of the price."""
    a, b = _positions(*upper), _positions(*lower)

    def sounding(line: dict, at) -> int:
        return line[max(o for o in line if o <= at)]
    return sum(1 for at in sorted(set(a) | set(b)) if (sounding(a, at) - sounding(b, at)) % DIATONIC_DEGREE_COUNT == 0)


def pair_shadows(pair: GeneratedSubjectPair) -> int:
    """A library pair's's shadows against its subject: S x CS1, plus S x CS2 when it carries a third line."""
    subject = (list(pair.subject_degrees), list(pair.subject_pitch_levels), list(pair.subject_durations))
    cs: list = [(list(pair.cs1_degrees), list(pair.cs1_pitch_levels), list(pair.cs1_durations))]
    if pair.cs2_degrees is not None:
        cs.append((list(pair.cs2_degrees), list(pair.cs2_pitch_levels), list(pair.cs2_durations)))
    return sum(line_shadows(subject, line) for line in cs)


def shadow_count(*, midi: list[list[int]], attack: list[list[int]], hi: int, lo: int) -> int:
    """The shadows of a SOLVED pair, from its per-cell MIDI and attack values (the terms' own reading)."""
    return sum(1 for c in range(len(midi[hi]))
               if (attack[hi][c] or attack[lo][c]) and abs(midi[hi][c] - midi[lo][c]) % PIECE_OCTAVE_SEMITONES == PIECE_OCTAVE_CLASS)
