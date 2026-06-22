"""Composition driver — brief in, .note/.mid/.trace out (v1 item 5).

Assembly chain: resolve brief -> generate subject pair -> FormalPlan
-> render exordium (exposition) + entries + episodes + cadences ->
piece-level checker -> writers. R016 holds at every renderer boundary
(each renderer asserts it; the exordium events are truncated here at
the exposition boundary). Faults are reported and traced, never
raised (D015).
"""

import dataclasses
import json
import logging
from fractions import Fraction
from pathlib import Path

import yaml

from brief.brief_resolver import resolve
from cadence.cadence_renderer import render_cadence
from checker.piece_checker import (
    PieceFault,
    PieceSection,
    _note_sounding_at,
    _pair_common_offsets,
    check_piece,
)
from common.constants import (
    _ROOT,
    CADENCE_TEMPLATES_PATH,
    HUMANISATION_DEFAULT_PROFILE,
)
from common.domain import (
    EntrySpec,
    ExordiumEvent,
    FormalPlan,
    GeneratedSubjectPair,
    HarmonicGrid,
    Instrument,
    Note,
    ResolvedBrief,
    Scoring,
)
from humanisation import humanise, load_profile
from humanisation.analysis import PhraseSpan
from planner.harmonic_planner import spell_lines
from entry.entry_renderer import render_entry
from episode.episode_renderer import render_episode
from figuration.figuration_renderer import render_figuration
from exordium.exordium_recipe import load_recipe, resolve_recipe
from exordium.exordium_writer import (
    _Event,
    _find_safe_octave,
    _pick_voice_octave,
    _write_mid,
    _write_note,
)
from planner import formal_planner
from scorer.evaluation_scorer import PieceScores, score_piece
from subject_generator.generate import generate
from subject_generator.metre import bar_length
from subject_generator.subject_writer import (
    VOICE_VELOCITIES,
    degrees_to_midi_with_octave,
)
from tracer import Fault, get_tracer, reset_tracer, set_trace_enabled

_logger: logging.Logger = logging.getLogger(__name__)

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"
INSTRUMENTS_DIR: Path = _ROOT / "data" / "instruments"
DEFAULT_TEMPO_BPM: int = 96


@dataclasses.dataclass(frozen=True)
class ComposeResult:
    plan:       FormalPlan
    notes:      list[Note]
    faults:     list[PieceFault]
    scores:     PieceScores
    note_path:  Path | None
    mid_path:   Path | None
    trace_path: Path | None


# ---------------------------------------------------------------------------
# Configuration helpers
# ---------------------------------------------------------------------------


def resolve_tension_curve(brief_dict: dict, affect: str) -> str:
    """Brief field wins; otherwise the affect's default (ruling 4)."""
    if "tension_curve" in brief_dict:
        return str(brief_dict["tension_curve"])
    affect_path: Path = AFFECTS_DIR / f"{affect.lower()}.yaml"
    assert affect_path.exists(), f"Affect file not found: {affect_path}"
    with affect_path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    assert "default_tension_curve" in data, (
        f"Affect {affect!r} has no default_tension_curve (ruling 4 requires one)"
    )
    return str(data["default_tension_curve"])


def harpsichord_scoring() -> Scoring:
    """v1 scoring: harpsichord, right hand = voice 0, left hand = voice 1.

    The instrument file models actuators (hands), not abstract voices;
    mapping hand ranges to the two voices gives each voice a real,
    playable register."""
    path: Path = INSTRUMENTS_DIR / "harpsichord.yaml"
    assert path.exists(), f"Instrument file not found: {path}"
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    actuators: dict[str, dict] = {a["name"]: a for a in data["actuators"]}
    rh: dict = actuators["right_hand"]
    lh: dict = actuators["left_hand"]

    def _inst(name: str, actuator: dict) -> Instrument:
        rng: list[int] = actuator["range"]
        tess_high: object = actuator.get("tessitura_high")
        tess_low: object = actuator.get("tessitura_low")
        return Instrument(
            name=name,
            sounding_low=int(rng[0]),
            sounding_high=int(rng[1]),
            written_low=int(rng[0]),
            written_high=int(rng[1]),
            transposition=0,
            monophonic=True,
            tessitura_high=int(tess_high) if tess_high is not None else None,
            tessitura_low=int(tess_low) if tess_low is not None else None,
        )

    return Scoring(
        assignments={
            0: _inst(name="harpsichord_rh", actuator=rh),
            1: _inst(name="harpsichord_lh", actuator=lh),
        },
        preferences={0: "high", 1: "low"},
    )


# ---------------------------------------------------------------------------
# Exordium rendering (exposition section)
# ---------------------------------------------------------------------------


def render_exordium(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    exposition_end: Fraction,
    harmonic_grid: HarmonicGrid,
) -> list[Note]:
    """Render the exordium recipe into Notes, R016-bounded to the
    exposition window [0, exposition_end).

    Octave choice reuses the exordium machinery's deterministic
    pickers (collision/crossing-aware); degrees are preserved from the
    resolved recipe events so the .note carries them. Chromatic
    spelling runs over ALL voices together at the end (spell_lines,
    v1_3_plan item 4): the exposition's voices agree on one mode per
    slot — the bar-4 false relation of the v1.2 Am pieces (#0014)
    cannot recur.
    """
    recipe = load_recipe(name=brief.exordium)
    resolved: list[ExordiumEvent] = resolve_recipe(
        recipe=recipe, pair=pair, brief=brief,
    )
    key: str = pair.home_key
    raw_by_voice: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {}
    voice_octaves: dict[int, int] = {}
    voice_events: dict[int, list[_Event]] = {}

    for rev in resolved:
        if rev.material == "silent":
            continue
        if rev.voice not in voice_octaves:
            if not voice_octaves:
                octave: int = _pick_voice_octave(
                    degrees=rev.degrees,
                    pitch_levels=rev.pitch_levels,
                    home_key=key,
                    opening_degree=rev.degrees[0],
                    default_octave=brief.opening_octave,
                )
            else:
                first_voice: int = min(voice_octaves)
                octave = voice_octaves[first_voice] - (rev.voice - first_voice)
        else:
            octave = voice_octaves[rev.voice]

        other_events: list[_Event] = []
        for v, evs in voice_events.items():
            if v != rev.voice:
                other_events.extend(evs)
        rev_end: Fraction = rev.onset + sum(rev.durations, Fraction(0))
        overlapping: list[_Event] = [
            e for e in other_events
            if e.onset < rev_end and rev.onset < e.onset + e.duration
        ]
        if overlapping:
            octave = _find_safe_octave(
                degrees=rev.degrees,
                pitch_levels=rev.pitch_levels,
                durations=rev.durations,
                other_events=overlapping,
                home_key=key,
                default_octave=octave,
                start=rev.onset,
            )
        voice_octaves[rev.voice] = octave

        pitches: list[int] = degrees_to_midi_with_octave(
            degrees=rev.degrees,
            pitch_levels=rev.pitch_levels,
            home_key=key,
            opening_degree=rev.degrees[0],
            opening_octave=octave,
        )
        # Anacrusis (v1.2 Phase R item 6): subject/answer entrances
        # take the breath — first note delayed and shortened; later
        # onsets unchanged so the recipe's event chaining holds.
        breath: Fraction = Fraction(0)
        if (
            rev.material in ("subject", "answer", "subject_inverted")
            and rev.durations
            and brief.anacrusis > 0
        ):
            breath = (
                brief.anacrusis if rev.durations[0] > brief.anacrusis
                else rev.durations[0] / 2
            )

        onset: Fraction = rev.onset
        for i, (degree, dur, pitch) in enumerate(
            zip(rev.degrees, rev.durations, pitches)
        ):
            note_onset: Fraction = onset + breath if i == 0 else onset
            note_dur: Fraction = dur - breath if i == 0 else dur
            if note_onset >= exposition_end:
                break  # R016: drop
            actual: Fraction = min(note_dur, exposition_end - note_onset)
            raw_by_voice.setdefault(rev.voice, []).append(
                (note_onset, actual, degree, pitch)
            )
            # Octave bookkeeping uses natural pitches; the +/-1 of a
            # later raise cannot change a collision-avoidance octave.
            voice_events.setdefault(rev.voice, []).append(_Event(
                onset=note_onset, duration=actual, pitch=pitch,
                channel=rev.voice, velocity=VOICE_VELOCITIES[rev.voice],
            ))
            onset += dur

    notes: list[Note] = []
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = (
        sorted(raw_by_voice.items())
    )
    for _voice, items in ordered:
        items.sort(key=lambda t: t[0])
    spelled_lines: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, _g, m in items], [o for o, _d, _g, _m in items])
            for _voice, items in ordered
        ],
        grid=harmonic_grid,
    )
    for (voice, items), pitches_v in zip(ordered, spelled_lines):
        for (note_onset, actual, degree, _nat), pitch in zip(items, pitches_v):
            notes.append(Note(
                pitch=pitch, onset=note_onset, duration=actual,
                voice=voice, degree=degree,
            ))

    # Tie suspensions (#0037, A007): the exposition's counter-subject may
    # carry a re-articulated suspension repeat; merge it through the same
    # shared tie the statement realiser (the CS gate) and the entry/
    # episode renderers use, so the exposition shows the suspension the
    # gate approved rather than an R015 re-articulation. Byte-identical
    # off the suspension path (no equal-pitch strong-beat repeat to merge).
    from subject_generator.harmony import tie_suspensions
    notes = tie_suspensions(notes=notes, metre=brief.metre)
    return notes


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------


def _plan_sections(plan: FormalPlan) -> list[PieceSection]:
    bl: Fraction = plan.bar_length
    sections: list[PieceSection] = []
    exposition_count: int = plan.voice_count
    by_bar: list[EntrySpec] = sorted(plan.entries, key=lambda e: e.bar)
    for idx, e in enumerate(by_bar):
        # Development/peroration entries led by the LOWER voice invert
        # the registers intentionally (the CS anchors below the lead's
        # subject — invertible counterpoint, L004): the crossing check
        # stays silent there. Exposition entries keep normal order.
        sections.append(PieceSection(
            name=f"entry@{e.bar}",
            start=(e.bar - 1) * bl,
            end=(e.bar - 1 + e.entry_bars) * bl,
            crossing_exempt=(
                idx >= exposition_count and e.lead_voice == 1
            ),
        ))
    for ep in plan.episodes:
        sections.append(PieceSection(
            name=f"episode@{ep.start_bar}",
            start=(ep.start_bar - 1) * bl,
            end=(ep.start_bar - 1 + ep.bars) * bl,
        ))
    for fg in plan.figurations:
        sections.append(PieceSection(
            name=f"figuration@{fg.start_bar}",
            start=(fg.start_bar - 1) * bl,
            end=(fg.start_bar - 1 + fg.bars) * bl,
        ))
    for c in plan.cadences:
        sections.append(PieceSection(
            name=f"cadence@{c.bar}",
            start=(c.bar - c.bars) * bl,
            end=c.bar * bl,
        ))
    return sorted(sections, key=lambda s: s.start)


def _humanisation_phrases(
    sections: list[PieceSection],
    total_whole: Fraction,
) -> list[PhraseSpan]:
    """Partition [0, total_whole) into contiguous phrases at section
    starts. A span is cadential when a cadence section opens within it —
    that is where the ritardando and the breath belong."""
    starts: list[Fraction] = sorted(
        {s.start for s in sections} | {Fraction(0)})
    cadence_starts: set[Fraction] = {
        s.start for s in sections if s.name.startswith("cadence")}
    bounds: list[Fraction] = [b for b in starts if b < total_whole]
    bounds.append(total_whole)
    spans: list[PhraseSpan] = []
    for lo, hi in zip(bounds, bounds[1:]):
        is_cadential: bool = any(lo <= cs < hi for cs in cadence_starts)
        spans.append(PhraseSpan(
            start=float(lo), end=float(hi), is_cadential=is_cadential))
    if not spans:
        return [PhraseSpan(start=0.0, end=float(total_whole), is_cadential=True)]
    return spans


def _thematic_spans(plan: FormalPlan, bl: Fraction) -> list[tuple[float, float]]:
    """Time spans (whole notes) where an entry states the subject — used
    to bring thematic material forward in the dynamics balance model."""
    return [
        (float((e.bar - 1) * bl), float((e.bar - 1 + e.entry_bars) * bl))
        for e in plan.entries
    ]


@dataclasses.dataclass(frozen=True)
class _SidecarNote:
    """The slice of a composed Note the humanisation replay needs — lets a
    persisted sidecar drive re-humanisation without the full domain Note.
    Matches the humanisation layer's SourceNote protocol."""

    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int


def _frac(value: Fraction) -> list[int]:
    return [value.numerator, value.denominator]


def _unfrac(pair: list[int]) -> Fraction:
    return Fraction(int(pair[0]), int(pair[1]))


def build_humanise_sidecar(
    notes: list[Note],
    plan: FormalPlan,
    sections: list[PieceSection],
    bl: Fraction,
    metre: tuple[int, int],
    tempo_bpm: int,
    spec: str,
    home_key: str,
) -> dict:
    """A self-contained, JSON-serialisable record of everything the
    humanisation pass needs to replay at *any* intensity: the mechanical
    notes plus the plan-derived phrase / thematic structure. Persisted
    next to a run so the lab can re-humanise (and re-render) on an
    intensity change without recomposing.

    `spec` is "instrument/style" (e.g. "harpsichord/baroque")."""
    instrument, _, style = spec.partition("/")
    assert instrument and style, (
        f"humanise profile must be 'instrument/style', got {spec!r}"
    )
    total_whole: Fraction = plan.total_bars * bl
    voices: set[int] = {n.voice for n in notes}
    phrases = _humanisation_phrases(sections=sections, total_whole=total_whole)
    return {
        "profile": spec,
        "metre": list(metre),
        "tempo_bpm": tempo_bpm,
        "bar_length": _frac(bl),
        "home_key": home_key,
        "base_velocity": {str(v): VOICE_VELOCITIES[v] for v in sorted(voices)},
        "phrases": [[p.start, p.end, p.is_cadential] for p in phrases],
        "thematic_spans": [
            [a, b] for a, b in _thematic_spans(plan=plan, bl=bl)
        ],
        "notes": [
            {"pitch": n.pitch, "onset": _frac(n.onset),
             "duration": _frac(n.duration), "voice": n.voice}
            for n in notes
        ],
    }


def humanise_events_from_sidecar(
    sidecar: dict, intensity: float,
) -> list[_Event]:
    """Re-run the humanisation pass from a persisted sidecar at the given
    intensity, producing MIDI events. Shared by compose (fresh sidecar)
    and the lab's intensity slider (stored sidecar) — one code path, so
    the slider hears exactly what compose would render at that value."""
    instrument, _, style = str(sidecar["profile"]).partition("/")
    profile = load_profile(instrument=instrument, style=style)
    notes: list[_SidecarNote] = [
        _SidecarNote(
            pitch=int(d["pitch"]), onset=_unfrac(d["onset"]),
            duration=_unfrac(d["duration"]), voice=int(d["voice"]),
        )
        for d in sidecar["notes"]
    ]
    base_velocity: dict[int, int] = {
        int(k): int(v) for k, v in sidecar["base_velocity"].items()
    }
    phrases = [
        PhraseSpan(start=float(p[0]), end=float(p[1]), is_cadential=bool(p[2]))
        for p in sidecar["phrases"]
    ]
    thematic = [(float(a), float(b)) for a, b in sidecar["thematic_spans"]]
    performed = humanise(
        notes=notes,
        base_velocity=base_velocity,
        profile=profile,
        metre=tuple(sidecar["metre"]),
        tempo_bpm=int(sidecar["tempo_bpm"]),
        bar_length=_unfrac(sidecar["bar_length"]),
        phrases=phrases,
        thematic_spans=thematic,
        intensity=intensity,
    )
    return [
        _Event(
            onset=p.onset, duration=p.duration, pitch=p.pitch,
            channel=p.voice, velocity=p.velocity,
        )
        for p in performed
    ]


def _split_pair(notes: list[Note]) -> tuple[list[Note], list[Note]] | None:
    """Sorted per-voice note lists for the two-voice texture, or None
    when either voice is absent."""
    a: list[Note] = sorted(
        (n for n in notes if n.voice == 0), key=lambda n: n.onset,
    )
    b: list[Note] = sorted(
        (n for n in notes if n.voice == 1), key=lambda n: n.onset,
    )
    if not a or not b:
        return None
    return a, b


def _last_vertical_before(
    notes: list[Note],
    boundary: Fraction,
) -> dict[int, int] | None:
    """The sounded vertical at the LAST common offset before *boundary*
    (#0008 seam contract): exactly the pair the D013 walk will compare
    with the next section's opening."""
    pair = _split_pair(notes=[n for n in notes if n.onset < boundary])
    if pair is None:
        return None
    a, b = pair
    offsets: list[Fraction] = _pair_common_offsets(a_notes=a, b_notes=b)
    if not offsets:
        return None
    t: Fraction = offsets[-1]
    na: Note | None = _note_sounding_at(vnotes=a, position=t)
    nb: Note | None = _note_sounding_at(vnotes=b, position=t)
    assert na is not None and nb is not None
    return {0: na.pitch, 1: nb.pitch}


def _first_vertical_within(
    notes: list[Note],
    start: Fraction,
    end: Fraction,
) -> dict[int, int] | None:
    """The sounded vertical at the FIRST common offset inside
    [start, end) — the adjacent stamp's opening as the D013 walk sees
    it (#0008 seam contract)."""
    pair = _split_pair(
        notes=[n for n in notes if start <= n.onset < end],
    )
    if pair is None:
        return None
    a, b = pair
    offsets: list[Fraction] = _pair_common_offsets(a_notes=a, b_notes=b)
    if not offsets:
        return None
    t: Fraction = offsets[0]
    na: Note | None = _note_sounding_at(vnotes=a, position=t)
    nb: Note | None = _note_sounding_at(vnotes=b, position=t)
    assert na is not None and nb is not None
    return {0: na.pitch, 1: nb.pitch}


def _faults_to_trace(
    faults: list[PieceFault],
    bl: Fraction,
    metre: tuple[int, int],
) -> list[Fault]:
    beat_unit: Fraction = Fraction(1, metre[1])
    out: list[Fault] = []
    for f in faults:
        bar: int = int(f.onset / bl) + 1
        beat: float = float((f.onset % bl) / beat_unit) + 1.0
        out.append(Fault(
            bar=bar, beat=beat, category=f.kind,
            message=f"voices {f.voices}: {f.detail}",
            severity=f.severity,
        ))
    return out


def compose(
    brief_dict: dict,
    output_dir: Path | None = None,
    tempo_bpm: int = DEFAULT_TEMPO_BPM,
    total_bars: int | None = None,
    trace: bool = True,
    humanise_profile: str | None = HUMANISATION_DEFAULT_PROFILE,
) -> ComposeResult:
    """Compose one piece from a brief dict. Deterministic per seed.

    `humanise_profile` ("instrument/style", e.g. "harpsichord/baroque")
    is the default renderer: the deterministic humanisation layer shapes
    the rendered MIDI only — the composition notes, the .note file, the
    checker and the scorer all keep the mechanical timing, because the
    performance shaping is a render-time concern, not a compositional
    one. Pass `humanise_profile=None` to render a mechanical .mid.
    """
    brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR,
        affects_dir=AFFECTS_DIR,
        brief=brief_dict,
    )
    curve: str = resolve_tension_curve(brief_dict=brief_dict, affect=brief.affect)
    scoring: Scoring = harpsichord_scoring()

    set_trace_enabled(trace)
    tracer = reset_tracer()
    trace_name: str = f"{brief.genre}_{brief.home_key}_{brief.seed}"
    tracer.start(
        genre=brief.genre,
        affect=brief.affect,
        key=brief.home_key,
        output_dir=output_dir,
        trace_name=trace_name,
    )

    # The figuration model (the prelude) opens cold on figuration: no
    # subject is generated or stated (prelude_probe.md §4, PD-2). The
    # imitative model generates its piece-clean pair as before — the
    # generator's own pair gate (v1.3 item 11) means every caller sees
    # the same subjects the pipeline composes.
    is_figuration: bool = brief.composition_model == "figuration"
    pair: GeneratedSubjectPair | None = None
    if not is_figuration:
        pair = generate(brief=brief)
        if pair.gesture is not None:
            # Phase S S1 (D003): name the head gesture that seeded the
            # subject's kopfmotiv (only set when gesture_pool_bias != 0).
            tracer.trace_decision(
                f"L1 Subject: kopfmotiv seeded by head gesture "
                f"{pair.gesture} (Phase S S1)"
            )

    plan: FormalPlan = formal_planner.plan(
        brief=brief,
        pair=pair,
        scoring=scoring,
        tension_curve=curve,
        total_bars=total_bars,
    )
    tracer.trace_plan(plan=plan, affect=brief.affect, tempo=tempo_bpm)

    bl: Fraction = bar_length(metre=brief.metre)

    all_notes: list[Note] = []

    # --- Render. The imitative model renders its exposition (exordium
    # recipe) + development entries here; the figuration model has no
    # entries and renders its body below (after the shared cadences).
    if not is_figuration:
        assert pair is not None
        entries_by_bar: list[EntrySpec] = sorted(plan.entries, key=lambda e: e.bar)
        exposition: list[EntrySpec] = entries_by_bar[:plan.voice_count]
        development: list[EntrySpec] = entries_by_bar[plan.voice_count:]
        exposition_end: Fraction = (
            exposition[-1].bar - 1 + exposition[-1].entry_bars
        ) * bl

        exordium_notes: list[Note] = render_exordium(
            pair=pair, brief=brief, exposition_end=exposition_end,
            harmonic_grid=plan.harmonic_grid,
        )
        all_notes.extend(exordium_notes)
        for e in exposition:
            section_notes: list[Note] = [
                n for n in exordium_notes
                if (e.bar - 1) * bl <= n.onset < (e.bar - 1 + e.entry_bars) * bl
            ]
            tracer.trace_render_section(spec=e, notes=section_notes, plan=plan)

        for e in development:
            entry_notes: list[Note] = render_entry(
                spec=e, pair=pair, bar_length=bl,
                harmonic_grid=plan.harmonic_grid,
                anacrusis=brief.anacrusis,
            )
            all_notes.extend(entry_notes)
            tracer.trace_render_section(spec=e, notes=entry_notes, plan=plan)
            tracer.trace_decision(
                f"L2d Entry bar {e.bar}: treatment={e.treatment} "
                f"delay={e.delay} octaves={ {v: o[0] for v, o in e.octaves.items()} }"
            )

    # Cadences are deterministic stamps: render them BEFORE the
    # episodes so the seam contract (#0008, OD-E) can hand each
    # episode the adjacent stamps' verticals. Entries (also stamps,
    # rendered above) and the exordium are already in all_notes.
    for c in plan.cadences:
        cadence_notes: list[Note] = render_cadence(
            spec=c,
            metre=brief.metre,
            templates_path=CADENCE_TEMPLATES_PATH,
            harmonic_grid=plan.harmonic_grid,
        )
        all_notes.extend(cadence_notes)
        tracer.trace_render_section(spec=c, notes=cadence_notes, plan=plan)

    sections: list[PieceSection] = _plan_sections(plan=plan)

    # The figuration body (prelude_probe.md §4.5): figure over bass,
    # realised directly from the progression grid. No adaptive seam
    # threading — the held bass makes every span parallel-safe with its
    # neighbours by construction.
    if is_figuration:
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            figuration_notes: list[Note] = render_figuration(
                spec=fg, scoring=scoring, bar_length=bl,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                figure_family=brief.figure_family,
            )
            all_notes.extend(figuration_notes)
            tracer.trace_render_section(spec=fg, notes=figuration_notes, plan=plan)

    # Episodes render in TIME order — the only adaptive renderer, so
    # by the time an episode renders, everything before it (stamps
    # plus earlier episodes) is real sounded music. Each receives the
    # previous music's closing vertical and, when the next section is
    # a stamp, that stamp's opening vertical (render-ahead).
    for ep in sorted(plan.episodes, key=lambda e: e.start_bar):
        ep_start: Fraction = (ep.start_bar - 1) * bl
        ep_end: Fraction = ep_start + ep.bars * bl
        next_stamp: PieceSection | None = next(
            (
                s for s in sections
                if s.start == ep_end and not s.name.startswith("episode")
            ),
            None,
        )
        episode_notes: list[Note] = render_episode(
            spec=ep,
            pair=pair,
            scoring=scoring,
            bar_length=bl,
            metre=brief.metre,
            harmonic_grid=plan.harmonic_grid,
            prev_seam=_last_vertical_before(notes=all_notes, boundary=ep_start),
            next_seam=(
                _first_vertical_within(
                    notes=all_notes, start=next_stamp.start, end=next_stamp.end,
                )
                if next_stamp is not None else None
            ),
        )
        all_notes.extend(episode_notes)
        tracer.trace_render_section(spec=ep, notes=episode_notes, plan=plan)

    all_notes.sort(key=lambda n: (n.onset, n.voice))
    tracer.trace_render_total(total_notes=len(all_notes))

    # --- Piece-level hard-fault gate (acceptance criterion 2).
    # Hard range = the INSTRUMENT's span for every voice. The per-hand
    # actuator ranges drive register planning (texture), but a voice
    # line crossing into the other hand's territory is ordinary
    # keyboard writing, not a fault (S001: performance practice — hand
    # redistribution — is out of scope).
    inst_lo: int = min(i.sounding_low for i in scoring.assignments.values())
    inst_hi: int = max(i.sounding_high for i in scoring.assignments.values())
    voice_ranges: dict[int, tuple[int, int]] = {
        v: (inst_lo, inst_hi) for v in scoring.assignments
    }
    faults: list[PieceFault] = check_piece(
        notes=all_notes,
        metre=brief.metre,
        sections=sections,
        voice_ranges=voice_ranges,
        harmonic_grid=plan.harmonic_grid,
    )
    tracer.trace_faults(faults=_faults_to_trace(
        faults=faults, bl=bl, metre=brief.metre,
    ))

    # --- Evaluation scorer (ruling 7: dashboard, not gate). The
    # hard-fault count is the criterion-2 quantity: ERRORS only
    # (D012 tiers, v1_3_plan item 10); warnings stay in the trace.
    error_count: int = sum(1 for f in faults if f.severity == "error")
    scores: PieceScores = score_piece(
        notes=all_notes,
        metre=brief.metre,
        home_key=brief.home_key,
        hard_fault_count=error_count,
    )
    tracer.trace_scores(scores=scores.as_dict())

    # --- Write outputs.
    note_path: Path | None = None
    mid_path: Path | None = None
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        note_events: list[_Event] = [
            _Event(
                onset=n.onset,
                duration=n.duration,
                pitch=n.pitch,
                channel=n.voice,
                velocity=VOICE_VELOCITIES[n.voice],
            )
            for n in all_notes
        ]
        # The .note artifact stays mechanical (it is the composition); only
        # the rendered .mid carries the performance shaping when requested.
        mid_events: list[_Event] = note_events
        if humanise_profile is not None:
            sidecar: dict = build_humanise_sidecar(
                notes=all_notes,
                plan=plan,
                sections=sections,
                bl=bl,
                metre=brief.metre,
                tempo_bpm=tempo_bpm,
                spec=humanise_profile,
                home_key=brief.home_key,
            )
            # Persist the replay record so the lab can re-humanise at a new
            # intensity without recomposing (listen-loop), then render.
            (output_dir / f"{trace_name}.humanise.json").write_text(
                json.dumps(sidecar), encoding="utf-8",
            )
            mid_events = humanise_events_from_sidecar(
                sidecar, brief.humanisation_intensity,
            )
        note_path = output_dir / f"{trace_name}.note"
        mid_path = output_dir / f"{trace_name}.mid"
        _write_note(events=note_events, metre=brief.metre, path=note_path)
        _write_mid(
            events=mid_events,
            metre=brief.metre,
            home_key=brief.home_key,
            path=mid_path,
            tempo_bpm=tempo_bpm,
        )
        _logger.info("wrote %s and %s", note_path, mid_path)

    trace_path: Path | None = tracer.write(output_dir)

    return ComposeResult(
        plan=plan,
        notes=all_notes,
        faults=faults,
        scores=scores,
        note_path=note_path,
        mid_path=mid_path,
        trace_path=trace_path,
    )
