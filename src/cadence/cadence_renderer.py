"""Cadence renderer -- formulaic stamps from data/cadences/templates.yaml.

Renders a CadenceSpec into absolute-time Notes for two voices
(soprano = lowest voice index in spec.octaves, bass = highest).
Intermediate cadences (HC, IAC) and the final PAC alike are template
stamps; v1 has no separate closing generator.

Pitch realisation is L025-explicit: every MIDI pitch comes from an
explicit (degree, octave) pair -- the planner supplies one octave per
template note in spec.octaves -- via diatonic_pos_to_midi. Nothing is
inferred from proximity.

Spec: docs/Tier4_Specs/cadence_renderer.md.
"""

import logging
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import (
    CADENCE_SUSPENSION_TYPES,
    CADENCE_TELL_TRILL,
    CADENCE_TEMPLATE_FOR_TYPE,
    CADENCE_TYPES,
    ORNAMENT_TRILL,
    TRILL_WRITTEN_OUT_TEMPLATES,
)
from common.domain import CadenceSpec, HarmonicGrid, Note, Scoring
from theory.grid_harmony import spell_lines
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from theory.metre import bar_length
from common.constants import CADENCE_BROADENING_DURATIONS
from theory.sg_constants import VALID_DURATIONS

_logger: logging.Logger = logging.getLogger(__name__)

# Lowest octave index the deceptive-cadence bass may be dropped to when
# keeping degree 6 inside a narrow instrument's compass (#0079). Matches the
# MIDI_OCTAVE_MIN floor the planners' octave search uses.
CADENCE_MIN_OCTAVE: int = 1

# CADENCE_BROADENING_DURATIONS (the cadential full-bar broadenings on top of
# VALID_DURATIONS) is imported from common.constants -- hoisted there so the
# notation output layer validates against the same composed universe (A007).


@dataclass(frozen=True)
class CadenceVoiceLine:
    degrees:   tuple[int, ...]
    durations: tuple[Fraction, ...]


@dataclass(frozen=True)
class CadenceTemplate:
    name:    str
    bars:    int
    soprano: CadenceVoiceLine
    bass:    CadenceVoiceLine


# ---------------------------------------------------------------------------
# Template loading
# ---------------------------------------------------------------------------


def load_cadence_template(
    templates_path: Path,
    name: str,
    metre: tuple[int, int],
) -> CadenceTemplate:
    """Load one (template, metre) entry, validating it defensively."""
    assert templates_path.exists(), f"Cadence templates not found: {templates_path}"
    with templates_path.open(encoding="ascii") as fh:
        data: dict = yaml.safe_load(fh)
    assert name in data, (
        f"Cadence template {name!r} not in {sorted(data)} ({templates_path})"
    )
    metre_key: str = f"{metre[0]}/{metre[1]}"
    entry: dict | None = data[name].get(metre_key)
    assert entry is not None, (
        f"Cadence template {name!r} has no {metre_key} variant; "
        f"available: {sorted(data[name])}"
    )

    bars: int = int(entry["bars"])
    assert bars >= 1, f"Template {name!r}: bars must be >= 1, got {bars}"
    bl: Fraction = bar_length(metre=metre)

    lines: dict[str, CadenceVoiceLine] = {}
    for voice_name in ("soprano", "bass"):
        v: dict = entry[voice_name]
        degrees: tuple[int, ...] = tuple(int(d) for d in v["degrees"])
        durations: tuple[Fraction, ...] = tuple(Fraction(s) for s in v["durations"])
        assert len(degrees) == len(durations), (
            f"Template {name!r} {voice_name}: {len(degrees)} degrees vs "
            f"{len(durations)} durations"
        )
        for d in degrees:
            assert 1 <= d <= 7, f"Template {name!r} {voice_name}: degree {d} out of range"
        for dur in durations:
            assert dur in VALID_DURATIONS or dur in CADENCE_BROADENING_DURATIONS, (
                f"Template {name!r} {voice_name}: duration {dur} not valid "
                f"(L006; cadential broadening allows {sorted(CADENCE_BROADENING_DURATIONS)})"
            )
        total: Fraction = sum(durations, Fraction(0))
        assert total == bl * bars, (
            f"Template {name!r} {voice_name}: durations sum to {total}, "
            f"expected {bl * bars} ({bars} bar(s) of {metre_key})"
        )
        lines[voice_name] = CadenceVoiceLine(degrees=degrees, durations=durations)

    return CadenceTemplate(
        name=name,
        bars=bars,
        soprano=lines["soprano"],
        bass=lines["bass"],
    )


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


def render_cadence(
    spec: CadenceSpec,
    metre: tuple[int, int],
    templates_path: Path,
    harmonic_grid: HarmonicGrid | None = None,
    scoring: Scoring | None = None,
) -> list[Note]:
    """Render a CadenceSpec into absolute-time Notes.

    The cadence occupies bars [spec.bar - spec.bars + 1 .. spec.bar]
    (1-based, resolution bar last). R016 is asserted: every emitted
    note lies inside that window.

    The template stamps the structural soprano + bass. When `scoring` names
    more than those two voices (a consort, #0081) the interior voice(s) are
    filled by `layer_interior_voice` against the frozen outer pair, so a
    three-voice cadence sounds three voices instead of leaving the tenor
    silent. Two-voice genres pass no extra voice and stay byte-identical.
    """
    assert spec.cadence_type in CADENCE_TYPES, (
        f"Unknown cadence_type {spec.cadence_type!r}; expected {sorted(CADENCE_TYPES)}"
    )
    if spec.suspension is not None:
        assert spec.suspension in CADENCE_SUSPENSION_TYPES, (
            f"Unknown suspension {spec.suspension!r}; "
            f"expected {sorted(CADENCE_SUSPENSION_TYPES)} or None"
        )
    assert len(spec.octaves) == 2, (
        f"v1 renders two voices; spec.octaves has {len(spec.octaves)} "
        f"entries: {sorted(spec.octaves)}"
    )

    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path,
        name=(
            spec.template if spec.template is not None
            else CADENCE_TEMPLATE_FOR_TYPE[spec.cadence_type]
        ),
        metre=metre,
    )
    assert template.bars == spec.bars, (
        f"CadenceSpec.bars={spec.bars} but template {template.name!r} "
        f"spans {template.bars} bar(s) -- planner and template disagree"
    )

    soprano_voice: int = min(spec.octaves)
    bass_voice: int = max(spec.octaves)

    # Pitch substitutions on the template (degrees only; octaves stay
    # aligned to the template positions supplied by the planner).
    soprano_degrees: list[int] = list(template.soprano.degrees)
    bass_degrees: list[int] = list(template.bass.degrees)
    if spec.cadence_type == "IAC":
        soprano_degrees[-1] = 3  # imperfect: soprano closes on the mediant
    if spec.cadence_type == "DC":
        bass_degrees[-1] = 6     # deceptive: bass moves 5 -> 6, not 5 -> 1

    sop_octaves: list[int] = list(spec.octaves[soprano_voice])
    bass_octaves: list[int] = list(spec.octaves[bass_voice])
    assert len(sop_octaves) == len(soprano_degrees), (
        f"spec.octaves[{soprano_voice}] has {len(sop_octaves)} entries for "
        f"{len(soprano_degrees)} soprano template notes"
    )
    assert len(bass_octaves) == len(bass_degrees), (
        f"spec.octaves[{bass_voice}] has {len(bass_octaves)} entries for "
        f"{len(bass_degrees)} bass template notes"
    )
    if spec.cadence_type == "DC":
        # 5 -> 6 is a step up in the same octave as the dominant, not a
        # leap to the planned tonic octave. Deterministic from explicit
        # data: reuse the preceding bass note's octave.
        bass_octaves[-1] = bass_octaves[-2]
        # ...but keep degree 6 inside the bass instrument's compass (#0079):
        # reusing the dominant's (often high) octave can drive the deceptive
        # 6 above a narrow consort bass's ceiling. Drop it by whole octaves
        # until it fits -- still a stepwise 5 -> 6 (an octave lower), chosen
        # explicitly here, never adjusted downstream (L025, D008). On the
        # keyboard the bass compass is wide, so this never fires and the
        # cadence is byte-identical.
        if scoring is not None:
            bass_hi: int = scoring.assignments[bass_voice].sounding_high
            _root_pc, _mode = parse_key(key=spec.local_key)
            _scale: tuple[int, ...] = (
                MAJOR_SCALE_ST if _mode == "major" else MINOR_SCALE_ST
            )

            def _deceptive_6_midi(octave: int) -> int:
                return diatonic_pos_to_midi(
                    pos=octave * 7 + (bass_degrees[-1] - 1),
                    root_pc=_root_pc, scale=_scale,
                )

            while (
                bass_octaves[-1] > CADENCE_MIN_OCTAVE
                and _deceptive_6_midi(bass_octaves[-1]) > bass_hi
            ):
                bass_octaves[-1] -= 1

    sop_positions: list[tuple[int, int, Fraction]] = _to_positions(
        degrees=soprano_degrees,
        octaves=sop_octaves,
        durations=list(template.soprano.durations),
    )
    bass_positions: list[tuple[int, int, Fraction]] = _to_positions(
        degrees=bass_degrees,
        octaves=bass_octaves,
        durations=list(template.bass.durations),
    )

    if spec.suspension is not None:
        sop_positions = _insert_suspension(
            sop_positions=sop_positions,
            bass_positions=bass_positions,
        )

    bl: Fraction = bar_length(metre=metre)
    start_offset: Fraction = bl * (spec.bar - spec.bars)
    end_offset: Fraction = bl * spec.bar
    root_pc, mode = parse_key(key=spec.local_key)

    # Both voices spelled TOGETHER when a grid is given (v1_3_plan
    # item 4): one mode per slot, no false relations inside the stamp.
    sop_raw: list[tuple[Fraction, int, int, Fraction]] = _voice_raw(
        positions=sop_positions, start_offset=start_offset,
        root_pc=root_pc, mode=mode,
    )
    bass_raw: list[tuple[Fraction, int, int, Fraction]] = _voice_raw(
        positions=bass_positions, start_offset=start_offset,
        root_pc=root_pc, mode=mode,
    )
    if harmonic_grid is not None:
        spelled: list[list[int]] = spell_lines(
            lines=[
                ([m for _o, m, _g, _d in sop_raw],
                 [o for o, _m, _g, _d in sop_raw]),
                ([m for _o, m, _g, _d in bass_raw],
                 [o for o, _m, _g, _d in bass_raw]),
            ],
            grid=harmonic_grid,
        )
        sop_pitches, bass_pitches = spelled
    else:
        sop_pitches = _cadential_raise(
            positions=sop_positions, midis=[m for _o, m, _g, _d in sop_raw],
            mode=mode,
        )
        bass_pitches = _cadential_raise(
            positions=bass_positions, midis=[m for _o, m, _g, _d in bass_raw],
            mode=mode,
        )

    # The cadential-trill TELL is realised here (operator ruling 2026-07-03:
    # ornaments are composed, never invented by the writers): the trillata
    # template writes the trill OUT in notes; any other drawn template
    # carries it as a SIGN on the soprano's penultimate note -- the one
    # resolving over the dominant into the close.
    sign_trill: bool = (
        CADENCE_TELL_TRILL in spec.tells
        and template.name not in TRILL_WRITTEN_OUT_TEMPLATES
    )
    if sign_trill:
        assert len(sop_raw) >= 2, (
            f"template {template.name!r} has {len(sop_raw)} soprano notes -- "
            f"a cadential trill needs a penultimate note to sit on"
        )
    notes: list[Note] = []
    for raw, pitches, voice in (
        (sop_raw, sop_pitches, soprano_voice),
        (bass_raw, bass_pitches, bass_voice),
    ):
        for k, ((onset, _nat, degree, dur), pitch) in enumerate(zip(raw, pitches)):
            ornament: str | None = (
                ORNAMENT_TRILL
                if sign_trill and voice == soprano_voice and k == len(sop_raw) - 2
                else None
            )
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur,
                voice=voice, degree=degree, ornament=ornament,
            ))

    # R016: the time-window contract, asserted before returning.
    for n in notes:
        assert start_offset <= n.onset < end_offset, (
            f"R016: cadence note onset {n.onset} outside "
            f"[{start_offset}, {end_offset})"
        )
        assert n.onset + n.duration <= end_offset, (
            f"R016: cadence note {n.onset}+{n.duration} crosses {end_offset}"
        )

    notes.sort(key=lambda n: (n.onset, n.voice))
    _logger.debug(
        "rendered %s cadence in %s at bar %d: %d notes",
        spec.cadence_type, spec.local_key, spec.bar, len(notes),
    )
    return notes


# ---------------------------------------------------------------------------
# Internals
# ---------------------------------------------------------------------------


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
    preparation + resolution halves.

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
