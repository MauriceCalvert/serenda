"""Cadence voice geometry -- the pure positional/pitch internals of the renderer.

These helpers turn a template's (degree, octave, duration) triples into diatonic
positions, insert a suspension preparation (and, once spelled, tie it over into its
dissonance), resolve positions to natural MIDI, and apply the pre-grid cadential
leading-tone raise. All are deterministic and depend only on explicit inputs (L025).

Split out of cadence_renderer for M008; the private names re-import back through
that facade so the existing test imports resolve unchanged.
"""

from fractions import Fraction

from common.constants import CADENCE_THIRD_MAJOR
from common.domain import CadenceSpec, Note
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    tie_suspensions,
)
from theory.sg_constants import VALID_DURATIONS


def _to_positions(
    degrees: list[int],
    octaves: list[int],
    durations: list[Fraction],
) -> list[tuple[int, int, Fraction]]:
    """Zip a voice line into (diatonic_pos, degree, duration) triples."""
    out: list[tuple[int, int, Fraction]] = []
    for degree, octave, dur in zip(degrees, octaves, durations):
        pos: int = octave * 7 + (degree - 1)
        out.append((pos, degree, dur))
    return out


def _insert_suspension(
    sop_positions: list[tuple[int, int, Fraction]],
    bass_positions: list[tuple[int, int, Fraction]],
) -> list[tuple[int, int, Fraction]]:
    """Split the soprano note over the last dominant bass note into
    preparation + resolution halves. The split is positional; once the line
    is spelled, `_tie_suspension` holds the preparation over from an
    equal-pitch predecessor on a strong-beat lean (#0361).

    Preparation pitch = resolution + one diatonic step (pos + 1), in
    the same explicit octave frame -- computed, never inferred from
    register context. The suspension TYPE (4-3/7-6/9-8) is planner
    metadata; the template's own voice-leading fixes the vertical
    interval, so all types insert the same +1-step preparation. The
    distinction becomes structural when the HarmonicGrid lands
    (post-v1, docs/Tier5_Guides/harmony_design.md).
    """
    # Locate the onset of the last bass note with degree 5.
    bass_onset: Fraction = Fraction(0)
    target_onset: Fraction | None = None
    for pos, degree, dur in bass_positions:
        if degree == 5:
            target_onset = bass_onset
        bass_onset += dur
    assert target_onset is not None, (
        "Suspension requested but the bass line has no dominant (degree 5) note"
    )

    # Find the soprano note sounding at that onset.
    sop_onset: Fraction = Fraction(0)
    idx: int | None = None
    for i, (pos, degree, dur) in enumerate(sop_positions):
        if sop_onset <= target_onset < sop_onset + dur:
            idx = i
            break
        sop_onset += dur
    assert idx is not None, (
        f"Suspension: no soprano note sounds at the dominant onset {target_onset}"
    )

    pos, degree, dur = sop_positions[idx]
    half: Fraction = dur / 2
    assert half in VALID_DURATIONS, (
        f"Suspension split produces invalid duration {half} from {dur} (L006)"
    )
    prep_pos: int = pos + 1
    prep_degree: int = (prep_pos % 7) + 1
    prepared: list[tuple[int, int, Fraction]] = list(sop_positions)
    prepared[idx:idx + 1] = [
        (prep_pos, prep_degree, half),
        (pos, degree, half),
    ]
    return prepared


def _tie_suspension(
    spec: CadenceSpec,
    notes: list[Note],
    soprano_voice: int,
    metre: tuple[int, int],
) -> list[Note]:
    """Hold the suspension's preparation over into its dissonance (#0361).

    `_insert_suspension` splits the soprano note over the dominant, so its preparation is
    attacked afresh. Where the soprano note before it already sounds that pitch and the lean
    falls on a strong beat, the pair is ONE held note -- merged by the shared tie every other
    suspension producer routes through (`theory.harmony.tie_suspensions`, A007), on the SPELLED
    notes so pitch equality is the sounding one. Elsewhere the preparation stays struck: a new
    pitch is an accented appoggiatura, not a suspension, and the tie never merges into a weak
    beat.

    Scoped to the soprano line -- the one the splice writes -- and only when a suspension was
    drawn: the template basses re-strike their dominant on strong beats by design (composta's
    5-5, doppia's doubled dominant, trillata's pulsing 5-5-5), which an all-voice tie would
    merge."""
    if spec.suspension is None:
        return notes
    soprano: list[Note] = [n for n in notes if n.voice == soprano_voice]
    others: list[Note] = [n for n in notes if n.voice != soprano_voice]
    return tie_suspensions(notes=soprano, metre=metre) + others


def _voice_raw(
    positions: list[tuple[int, int, Fraction]],
    start_offset: Fraction,
    root_pc: int,
    mode: str,
) -> list[tuple[Fraction, int, int, Fraction]]:
    """(onset, natural_midi, degree, duration) per template note."""
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    out: list[tuple[Fraction, int, int, Fraction]] = []
    onset: Fraction = start_offset
    for pos, degree, dur in positions:
        out.append((
            onset,
            diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale),
            degree,
            dur,
        ))
        onset += dur
    return out


def _cadential_raise(
    positions: list[tuple[int, int, Fraction]],
    midis: list[int],
    mode: str,
) -> list[int]:
    """The pre-grid cadential rule for isolated stamps (tests, tools):
    degree 7 moving to degree 1 in minor is raised one semitone."""
    out: list[int] = list(midis)
    for i, (_pos, degree, _dur) in enumerate(positions):
        if mode == "minor" and degree == 7 and i + 1 < len(positions):
            if positions[i + 1][1] == 1:
                out[i] += 1  # leading tone at the cadence
    return out


def _apply_picardy(
    spec: CadenceSpec,
    sop_raw: list[tuple[Fraction, int, int, Fraction]],
    sop_pitches: list[int],
    mode: str,
) -> list[int]:
    """The minor Picardy third (cadence_redesign.md sec 7.4): the one genuinely new
    renderer capability. When a minor-key final's spec carries
    `third_quality == major`, raise the tonic third the soprano sounds -- the final
    degree-3 landing of the tenth close -- one semitone to a MAJOR third. Over the
    root-position tonic this is a consonant major tenth (sec 3 prediction): no
    voice-leading fault, no crossing. Spelled enharmonically as a raised degree at
    engraving (L026), sharp internally. Applied AFTER spelling, so it holds on both
    the grid and the pre-grid path. A no-op for major keys, octave closes (no third
    sounded) and interiors."""
    if spec.third_quality != CADENCE_THIRD_MAJOR or mode != "minor":
        return sop_pitches
    assert sop_raw, "picardy: empty soprano line"
    last_degree: int = sop_raw[-1][2]
    assert last_degree == 3, (
        f"Picardy third_quality=major, but the final soprano lands on degree "
        f"{last_degree}, not 3 -- only the tenth close sounds a raisable third "
        f"(cadence_redesign.md sec 7.4); spec voicing={spec.voicing!r}"
    )
    raised: list[int] = list(sop_pitches)
    raised[-1] += 1
    return raised
