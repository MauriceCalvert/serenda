"""Render a selected chromatic skeleton to a listenable .mid (the surface).

D004: the planner produced the harmonic FORMULA (the ChordRegion sequence);
this binds it to the VM's broken-chord runner, which spins the melodic surface
(operator ruling 2026-08-14: migrate the probe to the VM). The skeleton becomes a
HarmonicGrid + FigurationSpec spans, exactly the inputs the realizer consumes.
Recursive tonicization is carried as local_key per region; within each
constant-key span the chords are diatonic to that key, so one VM span per region
realises it and the grid-driven chromatic spelling colours the dominants for free
(the #0294 pitch snap spells a minor key's raised leading tone at its true pitch).

The MIDI write and the humanisation pass are the shipped ones (A007): the
planner's notes stay mechanical (the composition), only the rendered .mid is
performance-shaped, mirroring the main driver.
"""

import json
import logging
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot, Note, Scoring
from common.domain_formation import Formation
from realizer.realize_authored import render_authored_arpeggio_span
from humanisation import humanise, load_profile
from humanisation.analysis import PhraseSpan
from theory.grid_harmony import alterations_from_chord, natural_scale_pcs
from theory.harmony import parse_key
from midi.subject_writer import VOICE_VELOCITIES
from exordium.exordium_writer import _Event, _write_mid, _write_note
from tracer import get_tracer, reset_tracer, set_trace_enabled

from chromatic.cp_types import ChordRegion, PanelResult
from chromatic.geometry import region_pcs

_logger: logging.Logger = logging.getLogger(__name__)

# Diatonic root degree of each function's chord; the dominant root is degree 5
# (its triad carries the leading tone via raised_natural_pcs).
_ROOT_DEGREE: dict[str, int] = {"T": 1, "PD": 4, "D": 5}


def _region_root_pc(region: ChordRegion) -> int:
    assert region.function in _ROOT_DEGREE, f"function {region.function!r}"
    scale: tuple[int, ...] = natural_scale_pcs(key=region.key)
    return scale[_ROOT_DEGREE[region.function] - 1]


def build_grid(regions: tuple[ChordRegion, ...], bar_length: Fraction) -> HarmonicGrid:
    """One HarmonicSlot per region (one bar each), contiguous from bar 1."""
    slots: list[HarmonicSlot] = []
    for i, region in enumerate(regions):
        chord: frozenset[int] = region_pcs(region=region)
        slots.append(HarmonicSlot(
            start=i * bar_length,
            end=(i + 1) * bar_length,
            local_key=region.key,
            function=region.function,
            numeral=region.numeral,
            root_pc=_region_root_pc(region=region),
            chord_pcs=chord,
            raised_natural_pcs=alterations_from_chord(
                chord_pcs=chord, local_key=region.key),
            is_dominant_prep=False,
        ))
    assert slots and slots[0].start == Fraction(0), "grid must start at bar 1"
    for a, b in zip(slots, slots[1:]):
        assert a.end == b.start, f"grid gap/overlap at {a.end} -> {b.start}"
    return HarmonicGrid(slots=tuple(slots))


def build_figuration_specs(regions: tuple[ChordRegion, ...]) -> list[FigurationSpec]:
    """Group consecutive same-key regions into figuration spans (each rendered
    in its own key frame). A modulation starts a new span."""
    specs: list[FigurationSpec] = []
    start_idx: int = 0
    for i in range(1, len(regions) + 1):
        boundary: bool = i == len(regions) or regions[i].key != regions[start_idx].key
        if boundary:
            specs.append(FigurationSpec(
                start_bar=start_idx + 1,
                bars=i - start_idx,
                from_key=regions[start_idx].key,
                lead_voice=0,
                # One root degree per bar (len == bars): a region IS a bar here, and
                # _ROOT_DEGREE is the same function -> degree reading build_grid uses
                # for root_pc, so the span's progression and its slots cannot disagree.
                progression=tuple(_ROOT_DEGREE[r.function] for r in regions[start_idx:i]),
            ))
            start_idx = i
    return specs


@dataclass(frozen=True)
class _SourceNote:
    """The SourceNote protocol slice the humanisation pass reads."""
    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int


def _phrases(specs: list[FigurationSpec], total: Fraction, bl: Fraction) -> list[PhraseSpan]:
    """One phrase per figuration span; the final span is cadential (the
    panel's close, where the breath belongs)."""
    spans: list[PhraseSpan] = []
    for idx, fg in enumerate(specs):
        lo: float = float((fg.start_bar - 1) * bl)
        hi: float = float((fg.start_bar - 1 + fg.bars) * bl)
        spans.append(PhraseSpan(start=lo, end=hi, is_cadential=(idx == len(specs) - 1)))
    if not spans:
        return [PhraseSpan(start=0.0, end=float(total), is_cadential=True)]
    return spans


def render_notes(
    result: PanelResult,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    figure_family: str,
) -> tuple[list[Note], HarmonicGrid, list[FigurationSpec]]:
    """Realise the selected skeleton to mechanical Notes via the VM's broken-chord runner,
    one span per constant-key region (operator ruling 2026-08-14: migrate the probe to the VM).

    `figure_family` is now a PROVENANCE LABEL only. The budget engine offered an 'arpeggio' and a
    'chromatic' figure family; the VM has one arpeggiation primitive, and the panel's chromaticism
    lives in the GRID (applied dominants, remote keys per region), not in the figure surface -- so
    every job renders through the same VM broken-chord and the label survives only in the filename
    and the `.json` record. It is still validated so a typo is a hard error, not a silent relabel."""
    assert figure_family in {"arpeggio", "chromatic"}, (
        f"chromatic panel figure_family {figure_family!r} is not a known label; the VM renders "
        f"both through broken_chord, but the label must be one the tool records.")
    regions: tuple[ChordRegion, ...] = result.skeleton.regions
    grid: HarmonicGrid = build_grid(regions=regions, bar_length=bar_length)
    specs: list[FigurationSpec] = build_figuration_specs(regions=regions)
    notes: list[Note] = []
    for fg in specs:
        notes.extend(render_authored_arpeggio_span(
            spec=fg, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=grid,
        ))
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes, grid, specs


def _humanised_events(
    notes: list[Note],
    specs: list[FigurationSpec],
    bar_length: Fraction,
    metre: tuple[int, int],
    tempo_bpm: int,
    profile_spec: str,
    intensity: float,
    total: Fraction,
    formation: Formation,
) -> list[_Event]:
    instrument, _, style = profile_spec.partition("/")
    assert instrument and style, f"profile must be 'instrument/style', got {profile_spec!r}"
    profile = load_profile(instrument=instrument, style=style)
    src: list[_SourceNote] = [
        _SourceNote(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=n.voice)
        for n in notes
    ]
    voices: set[int] = {n.voice for n in notes}
    performed = humanise(
        notes=src,
        base_velocity={v: VOICE_VELOCITIES[v] for v in sorted(voices)},
        profile=profile,
        metre=metre,
        tempo_bpm=tempo_bpm,
        bar_length=bar_length,
        phrases=_phrases(specs=specs, total=total, bl=bar_length),
        thematic_spans=(),
        intensity=intensity,
        melody=formation.select(profile.melody),
    )
    return [
        _Event(onset=p.onset, duration=p.duration, pitch=p.pitch,
               channel=p.voice, velocity=p.velocity)
        for p in performed
    ]


def _mechanical_events(notes: list[Note]) -> list[_Event]:
    return [
        _Event(onset=n.onset, duration=n.duration, pitch=n.pitch,
               channel=n.voice, velocity=VOICE_VELOCITIES[n.voice])
        for n in notes
    ]


def _provenance(result: PanelResult, home_key: str, figure_family: str) -> dict:
    """A reproducible record for each rendered candidate (s3.5 / s10)."""
    return {
        "home_key": home_key,
        "seed": result.seed,
        "figure_family": figure_family,
        "score": result.score,
        "r_term": result.r_term,
        "i_term": result.i_term,
        "selector": result.selector,
        "arc_cost": result.arc_cost,
        "vl_term": result.vl_term,
        "stasis": result.stasis,
        "regions": [
            {"numeral": r.numeral, "function": r.function, "key": r.key,
             "remoteness": r.remoteness}
            for r in result.skeleton.regions
        ],
        "vl_cost": list(result.skeleton.vl_cost),
    }


def write_panel(
    result: PanelResult,
    home_key: str,
    scoring: Scoring,
    output_dir: Path,
    name: str,
    bar_length: Fraction,
    metre: tuple[int, int],
    tempo_bpm: int,
    figure_family: str,
    humanise_profile: str | None,
    humanise_intensity: float,
) -> Path:
    """Render the selected skeleton and write <name>.mid/.note/.trace/.json
    into *output_dir*. Returns the .mid path."""
    set_trace_enabled(True)
    tracer = reset_tracer()
    tracer.start(genre="fantasia", affect="chromatic_panel", key=home_key,
                 output_dir=output_dir, trace_name=name)
    tracer.trace_decision(
        f"L1 ChromaticPanel: seed={result.seed} regions={len(result.skeleton.regions)} "
        f"score={result.score:.3f} (R={result.r_term:.3f} I={result.i_term:.3f} "
        f"arc={result.arc_cost:.3f})"
    )
    for i, r in enumerate(result.skeleton.regions):
        tracer.trace_decision(
            f"L2 region bar {i + 1}: {r.numeral} ({r.function}) in {r.key} "
            f"remoteness={r.remoteness}"
        )

    notes, _grid, specs = render_notes(
        result=result, scoring=scoring, bar_length=bar_length, metre=metre,
        figure_family=figure_family,
    )
    total: Fraction = len(result.skeleton.regions) * bar_length

    mechanical: list[_Event] = _mechanical_events(notes=notes)
    if humanise_profile is None:
        mid_events: list[_Event] = mechanical
    else:
        mid_events = _humanised_events(
            notes=notes, specs=specs, bar_length=bar_length, metre=metre,
            tempo_bpm=tempo_bpm, profile_spec=humanise_profile,
            intensity=humanise_intensity, total=total, formation=scoring.formation,
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    mid_path: Path = output_dir / f"{name}.mid"
    note_path: Path = output_dir / f"{name}.note"
    _write_mid(events=mid_events, metre=metre, home_key=home_key,
               path=mid_path, tempo_bpm=tempo_bpm,
               programs={v: inst.gm_program for v, inst in scoring.assignments.items()})
    _write_note(events=mechanical, metre=metre, path=note_path)
    (output_dir / f"{name}.json").write_text(
        json.dumps(_provenance(result=result, home_key=home_key,
                               figure_family=figure_family), indent=2),
        encoding="ascii",
    )
    tracer.trace_render_total(total_notes=len(notes))
    tracer.write(output_dir)
    _logger.info("wrote %s (%d notes)", mid_path, len(notes))
    return mid_path
