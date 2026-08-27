"""Render a retrieved Bach final (RetrievedFinal) into absolute-time Notes.

The stamped-clausula renderer (cadence_render_pipeline) is degree-driven: it
spells scale degrees onto a grid. A retrieved gesture is the opposite -- it
already IS Bach's pitches, so nothing is spelled or raised; it is transposed to
the piece's key by a pitch-class delta and octave-seated AS ONE, both voices
shifted together so Bach's own spacing and internal (chromatic) intervals
survive intact. The seat grounds the TOP line in the top voice's compass (the
soprano gesture in the soprano register), with the bass floor as the safety, so
the running upper voice hands off into the final by a leap bounded by its own
range rather than plummeting into the bass (finding 0316).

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


def _octave_shift(
    retrieved: RetrievedFinal, delta_pc: int, bass_floor: int, top_floor: int,
    top_target: int | None = None, bass_target: int | None = None,
) -> int:
    """The whole-gesture octave shift (a multiple of 12) that seats the retrieved final.

    With a register HANDOVER (register_authority.md S4.5, S5) -- `top_target`/`bass_target`
    the frame's per-voice gather target (the corpus close register, bass ~6 st below home) --
    the gesture is seated toward that target: its internal spacing is fixed, so one whole-octave
    shift serves both voices, chosen to centre the RESOLVING sonority on the two targets. This
    replaces the compass-floor seat with an idiomatic drop from the body (the ending "flows"
    into the close rather than plummeting to the register floor -- the owed-ears defect).

    Without a handover (`top_target`/`bass_target` None -- S1/legacy/non-prelude) the former rule
    stands: seat the gesture's TOP line at or above the TOP voice's floor (the soprano gesture in
    the soprano compass), never below it (finding 0316 -- no plummet into the bass).

    Both modes then apply two RAISE-only safeties: the bass never below its own floor, and (0316)
    the soprano never below the top voice's floor -- spacing preserved, both voices born in
    compass. The safeties are no-ops for a real prelude, whose gather target sits above both."""
    hi_low: int = min(m for _, _, m in retrieved.hi) + delta_pc
    lo_low: int = min(m for _, _, m in retrieved.lo) + delta_pc
    if top_target is None or bass_target is None:
        shift: int = -(-(top_floor - hi_low) // 12) * 12  # ceil((top_floor-hi_low)/12) * 12
    else:
        hi_end: int = retrieved.hi[-1][2] + delta_pc      # the resolving sonority: what the
        lo_end: int = retrieved.lo[-1][2] + delta_pc      # gather target measures (final bar)
        ideal: float = ((top_target - hi_end) + (bass_target - lo_end)) / 2
        shift = round(ideal / 12) * 12
    while lo_low + shift < bass_floor:                # bass safety: never below its own floor
        shift += 12
    while hi_low + shift < top_floor:                 # 0316 safety: soprano not into the bass
        shift += 12
    return shift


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
    top_floor: int = scoring.assignments[layout.top].sounding_low
    gather: dict[int, int] | None = spec.gather_target
    top_target: int | None = gather.get(layout.top) if gather is not None else None
    bass_target: int | None = gather.get(layout.bass) if gather is not None else None
    shift: int = _octave_shift(
        retrieved=retrieved, delta_pc=delta_pc, bass_floor=bass_floor, top_floor=top_floor,
        top_target=top_target, bass_target=bass_target)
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
