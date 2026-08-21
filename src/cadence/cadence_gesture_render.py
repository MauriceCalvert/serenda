"""Render a retrieved Bach final (RetrievedFinal) into absolute-time Notes.

The stamped-clausula renderer (cadence_render_pipeline) is degree-driven: it
spells scale degrees onto a grid. A retrieved gesture is the opposite -- it
already IS Bach's pitches, so nothing is spelled or raised; it is transposed to
the piece's key by a pitch-class delta and octave-seated AS ONE, both voices
shifted together so Bach's own spacing and internal (chromatic) intervals
survive intact and the bass lands on a grounded low tonic.

Deterministic (A005): the same spec + scoring yields the same notes.
"""

from fractions import Fraction

from common.domain import CadenceSpec, Note, RetrievedFinal, Scoring
from common import voice_layout
from theory.harmony import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key
from theory.metre import bar_length



def _degree(pitch: int, root_pc: int, scale: tuple[int, ...]) -> int:
    """The 1-based scale degree a pitch carries; a chromatic pitch takes the
    degree of the scale tone at or just below it (a raised 4 reads as degree 4).
    Used for the annotation surface only -- spelling reads the pitch + key."""
    rel: int = (pitch - root_pc) % 12
    at_or_below: list[int] = [i for i, st in enumerate(scale) if st <= rel]
    assert at_or_below, f"no scale degree at or below pc {rel}"
    return at_or_below[-1] + 1


def _octave_shift(retrieved: RetrievedFinal, delta_pc: int, bass_floor: int) -> int:
    """The whole-gesture octave shift (a multiple of 12) that grounds the gesture's
    LOWEST note on the first octave at or above the bass instrument's floor, so
    nothing sinks below the compass while the spacing is preserved. Anchoring the
    minimum (not the final) keeps a gesture that dips below its own close in
    range."""
    lowest: int = min(m for _, _, m in (*retrieved.hi, *retrieved.lo)) + delta_pc
    return -(-(bass_floor - lowest) // 12) * 12  # ceil((floor-lowest)/12) * 12


def render_retrieved(
    *,
    spec: CadenceSpec,
    metre: tuple[int, int],
    scoring: Scoring,
) -> list[Note]:
    """Transpose and seat spec.retrieved into Notes over the cadence's bars."""
    retrieved: RetrievedFinal = spec.retrieved
    assert retrieved is not None, "render_retrieved needs a retrieved final"
    root_pc, mode = parse_key(key=spec.local_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    delta_pc: int = (root_pc - retrieved.source_tonic_pc) % 12

    layout = voice_layout.from_scoring(scoring=scoring)
    bass_floor: int = scoring.assignments[layout.bass].sounding_low
    shift: int = _octave_shift(retrieved=retrieved, delta_pc=delta_pc, bass_floor=bass_floor)
    transpose: int = delta_pc + shift

    bl: Fraction = bar_length(metre=metre)
    start_offset: Fraction = bl * (spec.bar - spec.bars)
    end_offset: Fraction = bl * spec.bar

    notes: list[Note] = []
    for line, voice in ((retrieved.hi, layout.top), (retrieved.lo, layout.bass)):
        for i, (onset, dur, midi) in enumerate(line):
            pitch: int = midi + transpose
            onset_abs: Fraction = start_offset + onset
            # The resolving note of each voice is held to the barline, so the close
            # fills its bar rather than leaving a tail rest, and never overruns it
            # (R016): the last note's duration is the remaining window.
            last: bool = i == len(line) - 1
            duration: Fraction = end_offset - onset_abs if last else dur
            assert start_offset <= onset_abs < end_offset, (
                f"R016: retrieved-cadence onset {onset_abs} outside "
                f"[{start_offset}, {end_offset})")
            notes.append(Note(
                pitch=pitch, onset=onset_abs, duration=duration,
                voice=voice, degree=_degree(pitch, root_pc, scale),
                local_key=spec.local_key,
            ))
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
