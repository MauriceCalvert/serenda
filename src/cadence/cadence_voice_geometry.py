"""Cadence voice geometry -- the pure positional/pitch internals of the renderer.

These helpers turn a template's (degree, octave, duration) triples into diatonic
positions, insert a suspension preparation (and, once spelled, tie it over into its
dissonance), resolve positions to natural MIDI, apply the pre-grid cadential raises
(the leading tone and the Picardy third), assert that a grid states the stamp's own
harmonic rhythm before it spells it, and assert that a tenth close sounds the third its
spec drew. All are deterministic and depend only on explicit inputs (L025).

Split out of cadence_renderer for M008; the private names re-import back through
that facade so the existing test imports resolve unchanged.
"""

from fractions import Fraction

from cadence.cadence_template import CadenceTemplate, bass_harmonic_rhythm
from common.constants import CADENCE_THIRD_MAJOR, CADENCE_THIRD_MINOR
from common.domain import CadenceSpec, HarmonicGrid, Note
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    tie_suspensions,
)
from theory.sg_constants import VALID_DURATIONS

# The tonic third a tenth close sounds, in semitones above the tonic pitch class.
_MAJOR_THIRD_ST: int = 4
_MINOR_THIRD_ST: int = 3
_PITCH_CLASSES: int = 12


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
    register context. The suspension TYPE (4-3/7-6/9-8) is metadata:
    the trace prints it (`susp=`), and a clausula written for one figure
    declares it (final_family.yaml `figure`, `final_ninth`'s 9-8). No
    render code branches on it: the template's own voice-leading fixes
    the vertical interval, so every type inserts the same +1-step
    preparation. The harmonic grid spells the preparation's pitch like
    any other note of the stamp; it does not choose the interval either.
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
    5-5, doppia's doubled dominant, trillata's pulsing 5-5-5), and those re-strikes are not the
    splice's business. The scope is passed as `voices`, NOT by withholding the other parts: the
    tie tests the soprano's dissonance against what sounds under it, so a soprano handed its own
    line alone has no harmony to be dissonant with and can never tie."""
    if spec.suspension is None:
        return notes
    return tie_suspensions(notes=notes, metre=metre, voices=frozenset({soprano_voice}))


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


def _assert_grid_states_rhythm(
    *,
    grid: HarmonicGrid,
    template: CadenceTemplate,
    start_offset: Fraction,
    bl: Fraction,
) -> None:
    """The contract between a stamp and the grid it is spelled against (L017, #0393): inside the
    cadence window a slot may begin only where the template's bass moves to a new degree
    (`bass_harmonic_rhythm`), or on a barline, since the grid is built bar by bar. A boundary
    anywhere else is a second harmonic rhythm that disagrees with the stamp -- the fixed half-bar
    split that put `final_neighbour`'s beat-2 leading tone into the pre-dominant slot, where it
    stayed natural. The harmonic planner reads its cadence slots from the same bass
    (`harmonic_planner_cadence`), so a planned grid passes; a grid built any other way is refused
    rather than spelled."""
    end: Fraction = start_offset + template.bars * bl
    allowed: set[Fraction] = (
        {start_offset + onset for onset in bass_harmonic_rhythm(template=template)}
        | {start_offset + k * bl for k in range(template.bars)}
    )
    stray: list[Fraction] = sorted(
        s.start for s in grid.slots if start_offset < s.start < end and s.start not in allowed
    )
    assert not stray, (
        f"the harmonic grid starts a slot at {[str(t) for t in stray]} inside the {template.name!r} "
        f"cadence, where its bass does not move (bass onsets and barlines: "
        f"{[str(t) for t in sorted(allowed)]}) -- the grid and the stamp state two harmonic rhythms "
        f"(#0393); build the cadence's slots from its template (harmonic_planner_cadence)"
    )


def _cadential_raise(
    positions: list[tuple[int, int, Fraction]],
    midis: list[int],
    mode: str,
    third_quality: str | None,
) -> list[int]:
    """The pre-grid cadential rules, for a stamp rendered WITHOUT a harmonic grid (the
    entry-seam gate's context render, isolated stamps in tests and tools). With no slot
    to spell from, these stand in for the two raises the grid carries on the driver path:

    - the leading tone: degree 7 moving to degree 1 in minor is raised one semitone;
    - the minor Picardy third (cadence_redesign.md sec 7.4): a minor close whose spec
      drew `third_quality == major` raises the line's final degree-3 note -- the tonic
      third of the tenth close -- one semitone to a MAJOR third.

    Never applied on a grid (L017, #0387): there the grid is the one spelling authority
    and the Picardy third comes from its `picardy_third` major tonic slot; a second raise
    on top of it once sounded the third a semitone too high, a fourth above the bass."""
    assert positions, "cadential raise over an empty voice line"
    out: list[int] = list(midis)
    for i, (_pos, degree, _dur) in enumerate(positions):
        if mode == "minor" and degree == 7 and i + 1 < len(positions):
            if positions[i + 1][1] == 1:
                out[i] += 1  # leading tone at the cadence
    if mode != "minor" or third_quality != CADENCE_THIRD_MAJOR or positions[-1][1] != 3:
        return out
    out[-1] += 1  # the Picardy third of the final sonority
    return out


def _assert_drawn_third(
    *,
    spec: CadenceSpec,
    sop_raw: list[tuple[Fraction, int, int, Fraction]],
    sop_pitches: list[int],
    root_pc: int,
) -> None:
    """The contract between the third-quality DRAW and the sounded close, checked after
    spelling on BOTH render paths: a close that drew a `third_quality` (a tenth close)
    lands its soprano on the tonic third, and that third sounds exactly the drawn quality
    -- four semitones above the tonic for `major` (the Picardy third in minor), three for
    `minor`. A missing raise and a doubled one (#0387: the grid's major tonic slot plus a
    post-spelling raise, a fourth above the bass) both throw here instead of reaching the
    score. A no-op for a close that sounds no third (octave closes, open closes,
    interiors)."""
    if spec.third_quality is None:
        return
    assert spec.third_quality in (CADENCE_THIRD_MAJOR, CADENCE_THIRD_MINOR), (
        f"unknown third_quality {spec.third_quality!r}; expected "
        f"{CADENCE_THIRD_MAJOR!r} or {CADENCE_THIRD_MINOR!r}"
    )
    assert sop_raw and sop_raw[-1][2] == 3, (
        f"third_quality={spec.third_quality!r}, but the final soprano does not land on "
        f"degree 3 -- only the tenth close sounds a third (cadence_redesign.md sec 7.4); "
        f"spec voicing={spec.voicing!r}, template={spec.template!r}"
    )
    expected: int = (
        _MAJOR_THIRD_ST if spec.third_quality == CADENCE_THIRD_MAJOR else _MINOR_THIRD_ST
    )
    sounded: int = (sop_pitches[-1] - root_pc) % _PITCH_CLASSES  # lawcheck: L028 pitch-class wrap
    assert sounded == expected, (
        f"the {spec.local_key} close drew a {spec.third_quality} third, but its final "
        f"soprano (MIDI {sop_pitches[-1]}) sounds {sounded} semitones above the tonic, not "
        f"{expected} -- a raise is missing or applied twice (#0387); bar {spec.bar}, "
        f"template {spec.template!r}"
    )
