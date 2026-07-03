"""Composition driver -- brief in, .note/.mid/.trace out (v1 item 5).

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
    DEFAULT_TEMPO_BPM,
    HUMANISATION_DEFAULT_PROFILE,
    HUMANISATION_TICKS_PER_WHOLE,
    INSTRUMENTS_DIR,
    MIDI_PROGRAM_HARPSICHORD,
    NOTATION_OUTPUT,
)
from common.domain import (
    EntrySpec,
    FormalPlan,
    GeneratedSubjectPair,
    Instrument,
    Note,
    ResolvedBrief,
    Scoring,
)
from composition_model import get_model
from humanisation import humanise, load_profile
from humanisation.analysis import PhraseSpan
from humanisation.curve import ControlCurve, build_dynamic_curves
from humanisation.engine import Humaniser, REAL_HUMANISER
from humanisation.target import RenderTarget, VoiceCurves
from mix.ensemble import EnsembleBinding, EnsembleMix, load_ensemble
from mix.resolve import MixPlan, resolve_mix_plan
from output.engrave import engrave_score
from output.ornament_realise import realise_ornaments
from episode.episode_renderer import render_episode
from exordium.exordium_writer import (
    _Event,
    MidiWriter,
    NoteWriter,
    NOTE_WRITER,
    REAL_MID_WRITER,
)
from planner import formal_planner
from scorer.evaluation_scorer import PieceScores, score_piece
from theory.metre import bar_length
from subject_generator.subject_writer import VOICE_VELOCITIES
from tracer import Fault, reset_tracer, set_trace_enabled

_logger: logging.Logger = logging.getLogger(__name__)

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"


@dataclasses.dataclass(frozen=True)
class ComposeResult:
    plan:       FormalPlan
    notes:      list[Note]
    faults:     list[PieceFault]
    scores:     PieceScores
    note_path:  Path | None
    mid_path:   Path | None          # the SCORE render (mechanical, signed surface sounded)
    trace_path: Path | None
    human_mid_path: Path | None = None  # the PERFORMANCE render (humanised + target + mix)
    musicxml_path: Path | None = None
    lilypond_path: Path | None = None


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


def _capability_fields(actuator: dict) -> dict[str, int | None]:
    """The capability-port fields read off an instrument's actuator block
    (#0111 Stage 0): the natural-brass fundamental, the physical leap ceiling,
    and the simultaneity. Shared by the keyboard and consort builders (A007) so
    one actuator reading feeds `Instrument.harmonics_fundamental` /
    `physical_max_leap` / `max_simultaneous`. Unconsumed in Phase 1."""
    hf: object = actuator.get("harmonics_fundamental")
    ml: object = actuator.get("max_leap")
    ms: object = actuator.get("max_simultaneous")
    return {
        "harmonics_fundamental": int(hf) if hf is not None else None,
        "physical_max_leap": int(ml) if ml is not None else None,
        "max_simultaneous": int(ms) if ms is not None else 1,
    }


def harpsichord_scoring(voice_count: int = 2) -> Scoring:
    """Keyboard scoring: all voices ride ONE harpsichord (one body), the top
    voice on the right hand, the bottom on the left, any inner voices on the
    right hand's register too.

    The instrument file models actuators (hands), not abstract voices; mapping
    hand ranges to voices gives each voice a real, playable register. For the
    historical duet (voice_count == 2) this is byte-identical to the old
    right-hand/left-hand pair. A chordal keyboard texture (voice_count == 3)
    seats the extra upper voice on the right hand -- every voice still shares the
    `harpsichord` body, so the playability veto (#0075) groups them under one
    physical instrument (the two-hands / hand-span check), not a consort."""
    assert voice_count >= 2, (
        f"keyboard scoring needs at least two voices (a line per hand), "
        f"got {voice_count}"
    )
    path: Path = INSTRUMENTS_DIR / "harpsichord.yaml"
    assert path.exists(), f"Instrument file not found: {path}"
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    actuators: dict[str, dict] = {a["name"]: a for a in data["actuators"]}
    rh: dict = actuators["right_hand"]
    lh: dict = actuators["left_hand"]

    gm: object = data.get("gm_program")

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
            gm_program=int(gm) if gm is not None else MIDI_PROGRAM_HARPSICHORD,
            # Both hands ride ONE physical harpsichord: same body, so the
            # compass clamp (#0074) unions them -- a line crossing into the
            # other hand's register is keyboard writing (S001), not a fault.
            body="harpsichord",
            **_capability_fields(actuator),
        )

    # The bottom voice takes the left hand; every voice above it the right hand.
    # The duet keeps voice 0 = rh, voice 1 = lh exactly (byte-identical).
    bass_voice: int = voice_count - 1
    assignments: dict[int, Instrument] = {}
    preferences: dict[int, str] = {}
    for v in range(voice_count):
        if v == bass_voice:
            assignments[v] = _inst(name="harpsichord_lh", actuator=lh)
            preferences[v] = "low"
        else:
            assignments[v] = _inst(name="harpsichord_rh", actuator=rh)
            preferences[v] = "high" if v == 0 else "mid"
    return Scoring(assignments=assignments, preferences=preferences)


def _monophonic_instrument(name: str) -> Instrument:
    """Build an Instrument from a single-actuator (monophonic) instrument
    file, e.g. a recorder. One voice rides one such instrument, so the
    instrument's whole range is the voice's register frame -- no hand-sharing
    (three_voice_texture.md TV-3, G3 dissolved)."""
    path: Path = INSTRUMENTS_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"Forces names instrument {name!r} but {path} does not exist; "
        f"fix the genre's forces list or add the instrument file"
    )
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    actuators: list = data["actuators"]
    assert len(actuators) == 1, (
        f"a forces voice rides ONE monophonic actuator, but {name!r} has "
        f"{len(actuators)} actuators; forces is for single-line instruments "
        f"(recorders, flute), not the harpsichord pair"
    )
    actuator: dict = actuators[0]
    rng: list[int] = actuator["range"]
    assert len(rng) == 2 and rng[0] < rng[1], (
        f"{name!r} actuator range must be [low, high] with low < high, "
        f"got {rng!r}"
    )
    tess_high: object = actuator.get("tessitura_high")
    tess_low: object = actuator.get("tessitura_low")
    gm: object = data.get("gm_program")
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
        gm_program=int(gm) if gm is not None else MIDI_PROGRAM_HARPSICHORD,
        # One consort voice = its own physical instrument: its own body, so
        # the compass clamp (#0074) gates this voice on THIS instrument's
        # range alone, not the consort-wide union.
        body=name,
        **_capability_fields(actuator),
    )


def scoring_from_forces(forces: tuple[str, ...]) -> Scoring:
    """Score a consort: voice i rides instrument forces[i] (top to bottom).
    The declarative Forces axis (A003) -- the genre's `forces:` list drives
    the scoring instead of the hard-coded harpsichord pair. Highest voice
    prefers "high", lowest "low", any inner voices "mid"."""
    assert len(forces) >= 1, "forces must name at least one instrument"
    n: int = len(forces)

    def _pref(i: int) -> str:
        if i == 0:
            return "high"
        if i == n - 1:
            return "low"
        return "mid"

    return Scoring(
        assignments={i: _monophonic_instrument(name) for i, name in enumerate(forces)},
        preferences={i: _pref(i) for i in range(n)},
    )


def scoring_from_ensemble(binding: EnsembleBinding) -> Scoring:
    """Score a consort from an ensemble's PLANNER-facing binding (render_mix spec
    section 2.1). The binding carries instrument stems only -- exactly the map
    `forces:` already used -- so this delegates to `scoring_from_forces` and the
    Scoring (and thus the engraved .note) is byte-identical to the equivalent
    `forces:` genre. The `isinstance` gate is the machine-enforced A005 boundary:
    a render-bearing `EnsembleMix` can never reach the scoring pass (spec row 3)."""
    assert isinstance(binding, EnsembleBinding), (
        f"scoring_from_ensemble takes the planner-facing EnsembleBinding, not "
        f"{type(binding).__name__}; the loader split keeps render fields "
        f"(level_db, pan, mix...) out of scoring so they cannot perturb the "
        f"engraved octave/compass decisions (A005 boundary)"
    )
    return scoring_from_forces(binding.instruments)


def _assert_profiles_match(*, ensemble_mix: EnsembleMix, profile: str | None) -> None:
    """The ensemble's per-voice humanise `profile` (render_mix spec section 2) must
    agree with the render's humanise profile. The humanisation pass takes ONE
    'instrument/style' profile today, so every voice's ensemble profile must equal
    that instrument -- a heterogeneous-profile consort is a separate future axis
    (per-voice humanisation), thrown on here rather than silently ignored, so the
    `profile` field is a load-bearing contract, not decoration. A None profile (a
    mechanical render) has nothing to match."""
    if profile is None:
        return
    instrument, _, _style = profile.partition("/")
    mismatched: list[str] = sorted({p for p in ensemble_mix.profiles if p != instrument})
    assert not mismatched, (
        f"ensemble profiles {mismatched} do not match the humanise instrument "
        f"{instrument!r} (from humanise_profile {profile!r}); the humanisation "
        f"pass is single-profile, so every voice's ensemble profile must equal "
        f"the humanise instrument (per-voice humanisation is a separate axis)"
    )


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
        # subject -- invertible counterpoint, L004): the crossing check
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


def _phrase_bounds(
    sections: list[PieceSection],
    total_whole: Fraction,
) -> list[tuple[Fraction, Fraction, bool]]:
    """Partition [0, total_whole) into contiguous phrases at section starts, as
    EXACT (start, end, is_cadential) Fraction spans. A span is cadential when a
    cadence section opens within it. The Fraction core shared by
    `_humanisation_phrases` (the float-stamped humanisation grid) and the
    contrapuntal-function schedule (which needs exact onsets to align its phrase
    rows with the renderer's rep onsets, A007)."""
    starts: list[Fraction] = sorted(
        {s.start for s in sections} | {Fraction(0)})
    cadence_starts: set[Fraction] = {
        s.start for s in sections if s.name.startswith("cadence")}
    bounds: list[Fraction] = [b for b in starts if b < total_whole]
    bounds.append(total_whole)
    spans: list[tuple[Fraction, Fraction, bool]] = []
    for lo, hi in zip(bounds, bounds[1:]):
        is_cadential: bool = any(lo <= cs < hi for cs in cadence_starts)
        spans.append((lo, hi, is_cadential))
    if not spans:
        return [(Fraction(0), total_whole, True)]
    return spans


def _humanisation_phrases(
    sections: list[PieceSection],
    total_whole: Fraction,
) -> list[PhraseSpan]:
    """The humanisation phrase grid: `_phrase_bounds` stamped to float
    PhraseSpans (the humanisation layer is float-keyed). Byte-identical to the
    historic partition -- the bounds are the same, only the float cast moved into
    the shared core."""
    return [
        PhraseSpan(start=float(lo), end=float(hi), is_cadential=cad)
        for lo, hi, cad in _phrase_bounds(sections=sections, total_whole=total_whole)
    ]


def _thematic_spans(plan: FormalPlan, bl: Fraction) -> list[tuple[float, float]]:
    """Time spans (whole notes) where an entry states the subject -- used
    to bring thematic material forward in the dynamics balance model."""
    return [
        (float((e.bar - 1) * bl), float((e.bar - 1 + e.entry_bars) * bl))
        for e in plan.entries
    ]


@dataclasses.dataclass(frozen=True)
class _SidecarNote:
    """The slice of a composed Note the humanisation replay needs -- lets a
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
    programs: dict[int, int],
) -> dict:
    """A self-contained, JSON-serialisable record of everything the
    humanisation pass needs to replay at *any* intensity: the mechanical
    notes plus the plan-derived phrase / thematic structure. Persisted
    next to a run so the lab can re-humanise (and re-render) on an
    intensity change without recomposing.

    `spec` is "instrument/style" (e.g. "harpsichord/baroque").
    `programs` maps voice -> GM program; persisted (JSON-string keys) so the
    re-render carries each voice's scored timbre instead of defaulting to the
    harpsichord (#0104). Read back with `programs_from_sidecar`."""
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
        "programs": {str(v): int(p) for v, p in programs.items()},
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


def programs_from_sidecar(sidecar: dict) -> dict[int, int] | None:
    """The per-voice GM program map persisted by `build_humanise_sidecar`,
    with its JSON-string keys coerced back to int voice indices (#0104).
    Returns None when the sidecar predates the field (a run rendered before
    programs were persisted) so the re-render falls back to the harpsichord
    default exactly as it did then -- no regression for old runs, and keyboard
    sidecars (whose program *is* the harpsichord) are unaffected either way."""
    raw = sidecar.get("programs")
    if raw is None:
        return None
    return {int(v): int(p) for v, p in raw.items()}


def humanise_events_and_labels_from_sidecar(
    sidecar: dict, intensity: float,
    *,
    humaniser: Humaniser = REAL_HUMANISER,
) -> tuple[list[_Event], dict[int, dict[int, str]]]:
    """Re-run the humanisation pass from a persisted sidecar at the given
    intensity, producing MIDI events AND the per-voice abstract articulation
    labels (perf-render P3, keyed by humanised onset tick). Shared by compose
    (fresh sidecar) and the lab's intensity slider (stored sidecar) -- one code
    path, so the slider hears exactly what compose would render at that value.
    The labels (and, in compose, the dynamic curve) are recomputed here rather
    than stored in the sidecar JSON, because they depend on the replay
    intensity -- a statically stored curve would be wrong at any other slider
    position."""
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
    performed, labels = humaniser.humanise_with_labels(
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
    events: list[_Event] = [
        _Event(
            onset=p.onset, duration=p.duration, pitch=p.pitch,
            channel=p.voice, velocity=p.velocity,
        )
        for p in performed
    ]
    return events, labels


def humanise_events_from_sidecar(
    sidecar: dict, intensity: float,
    *,
    humaniser: Humaniser = REAL_HUMANISER,
) -> list[_Event]:
    """The events-only sidecar replay (back-compat for the lab and tests). See
    `humanise_events_and_labels_from_sidecar`."""
    events, _labels = humanise_events_and_labels_from_sidecar(
        sidecar=sidecar, intensity=intensity, humaniser=humaniser)
    return events


def _build_render_curves(
    target: RenderTarget | None,
    events: list[_Event],
    labels_by_voice: dict[int, dict[int, str]],
) -> dict[int, VoiceCurves] | None:
    """The per-voice curves/labels the writer needs for a render target
    (perf-render P2/P3). `None` for `target=None` or a velocity+duration target
    (the keyboard byte-identity path): nothing for the writer to emit. A cc-mode
    target gets the dynamic curve (built from the final events); a keyswitch-mode
    target gets the articulation labels."""
    if target is None:
        return None
    want_cc: bool = target.dynamic_mode == "cc"
    want_ks: bool = target.artic_mode == "keyswitch"
    if not (want_cc or want_ks):
        return None
    dynamic: dict[int, ControlCurve] = (
        build_dynamic_curves(events) if want_cc else {})
    voices: set[int] = set(dynamic)
    if want_ks:
        voices |= set(labels_by_voice)
    return {
        voice: VoiceCurves(
            dynamic=dynamic.get(voice),
            articulation=labels_by_voice.get(voice, {}) if want_ks else {},
        )
        for voice in voices
    }


def _by_voice_sorted(notes: list[Note]) -> dict[int, list[Note]]:
    """Per-voice onset-sorted note lists, one entry per voice present."""
    out: dict[int, list[Note]] = {}
    for v in sorted({n.voice for n in notes}):
        out[v] = sorted((n for n in notes if n.voice == v), key=lambda n: n.onset)
    return out


def _seam_vertical_at(
    by_voice: dict[int, list[Note]],
    pick: int,
) -> dict[int, int] | None:
    """The sounded vertical of EVERY present voice at the common offset
    *pick* selects from the OUTER pair's shared offsets (#0008 seam
    contract). pick=-1 = the last such offset, 0 = the first. The outer
    pair anchors the offset (it is the widest, always-present frame the
    D013 walk compares across the boundary); interior voices are sampled
    too when they sound there. For the two-voice texture the outer pair is
    {0, 1} and the result is byte-identical to the old pair-only form."""
    voices: list[int] = sorted(by_voice)
    if len(voices) < 2:
        return None
    a: list[Note] = by_voice[voices[0]]
    b: list[Note] = by_voice[voices[-1]]
    if not a or not b:
        return None
    offsets: list[Fraction] = _pair_common_offsets(a_notes=a, b_notes=b)
    if not offsets:
        return None
    t: Fraction = offsets[pick]
    seam: dict[int, int] = {}
    for v in voices:
        nv: Note | None = _note_sounding_at(vnotes=by_voice[v], position=t)
        if nv is not None:
            seam[v] = nv.pitch
    # The outer pair sounds at a shared offset by construction.
    assert voices[0] in seam and voices[-1] in seam
    return seam


def _last_vertical_before(
    notes: list[Note],
    boundary: Fraction,
) -> dict[int, int] | None:
    """The sounded vertical at the LAST common offset before *boundary*
    (#0008 seam contract): the frame the D013 walk compares with the next
    section's opening."""
    return _seam_vertical_at(
        by_voice=_by_voice_sorted([n for n in notes if n.onset < boundary]),
        pick=-1,
    )


def _first_vertical_within(
    notes: list[Note],
    start: Fraction,
    end: Fraction,
) -> dict[int, int] | None:
    """The sounded vertical at the FIRST common offset inside [start, end)
    -- the adjacent stamp's opening as the D013 walk sees it (#0008 seam
    contract)."""
    return _seam_vertical_at(
        by_voice=_by_voice_sorted([n for n in notes if start <= n.onset < end]),
        pick=0,
    )


def _expand_reprises(
    events: list[_Event],
    reprises: list[tuple[int, int]],
    bar_length: Fraction,
) -> list[_Event]:
    """Realise repeats at performance time (A004). Each reprise is an
    inclusive 1-based bar range; in performance order, each is sounded
    twice, the segments laid contiguously -- so binary [(1,8),(9,16)] plays
    A A B B. The reprises must partition the piece (the periodic model's
    two halves do); an empty list returns the events unchanged (the
    through-composed models perform once)."""
    if not reprises:
        return events
    out: list[_Event] = []
    cursor: Fraction = Fraction(0)
    for start_bar, end_bar in reprises:
        seg_start: Fraction = (start_bar - 1) * bar_length
        seg_end: Fraction = end_bar * bar_length
        seg_len: Fraction = seg_end - seg_start
        segment: list[_Event] = [
            e for e in events if seg_start <= e.onset < seg_end
        ]
        for _pass in range(2):
            for e in segment:
                out.append(_Event(
                    onset=cursor + (e.onset - seg_start),
                    duration=e.duration,
                    pitch=e.pitch,
                    channel=e.channel,
                    velocity=e.velocity,
                ))
            cursor += seg_len
    return out


def _expand_reprise_labels(
    labels_by_voice: dict[int, dict[int, str]],
    reprises: list[tuple[int, int]],
    bar_length: Fraction,
) -> dict[int, dict[int, str]]:
    """Remap the articulation labels through the SAME reprise transform as
    `_expand_reprises` (A004), so a label still lines up with its note's
    post-reprise onset tick. Without this, a keyswitch-mode render of a
    reprising genre would drop the keyswitch on every repeated note (the label
    key would still point at the pre-reprise tick). Mirrors `_expand_reprises`
    note-for-note: each segment is sounded twice, the label onset (tick on the
    humanisation grid) carried by `cursor + (onset - seg_start)` and re-ticked
    exactly as the event is."""
    if not reprises:
        return labels_by_voice
    out: dict[int, dict[int, str]] = {}
    cursor: Fraction = Fraction(0)
    for start_bar, end_bar in reprises:
        seg_start: Fraction = (start_bar - 1) * bar_length
        seg_end: Fraction = end_bar * bar_length
        seg_len: Fraction = seg_end - seg_start
        for _pass in range(2):
            for voice, labels in labels_by_voice.items():
                voice_out: dict[int, str] = out.setdefault(voice, {})
                for tick, label in labels.items():
                    onset: Fraction = Fraction(tick, HUMANISATION_TICKS_PER_WHOLE)
                    if seg_start <= onset < seg_end:
                        new_onset: Fraction = cursor + (onset - seg_start)
                        new_tick: int = int(
                            new_onset * HUMANISATION_TICKS_PER_WHOLE)
                        voice_out[new_tick] = label
            cursor += seg_len
    return out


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
    tempo_bpm: int | None = None,
    total_bars: int | None = None,
    trace: bool = True,
    humanise_profile: str | None = HUMANISATION_DEFAULT_PROFILE,
    target: RenderTarget | None = None,
    *,
    note_writer: NoteWriter = NOTE_WRITER,
    mid_writer: MidiWriter = REAL_MID_WRITER,
    humaniser: Humaniser = REAL_HUMANISER,
    notation: bool | None = None,
) -> ComposeResult:
    """Compose one piece from a brief dict. Deterministic per seed.

    `tempo_bpm` overrides the playback tempo; when None (the default) the
    genre's own tempo is used (a dance carries its characteristic speed),
    falling back to DEFAULT_TEMPO_BPM for genres that declare none.

    Two .mid renders (operator ruling 2026-07-03): `X.mid` is the SCORE
    render -- mechanical timing, the engraved surface with its composed
    ornament signs sounded (deterministic trill realisation), no
    performance shaping. `X.human.mid` is the PERFORMANCE render --
    `humanise_profile` ("instrument/style", e.g. "harpsichord/baroque")
    shapes it, and the target dialect and ensemble mix ride it. The
    composition notes, the .note file, the checker and the scorer all keep
    the mechanical, SIGNED surface. Pass `humanise_profile=None` to skip
    the performance render.

    `target` (a RenderTarget) selects the render engine's dialect
    (perf-render spec). The default `None` is byte-identical to today: no
    CC, the keyboard corpus path. A `cc`-mode target (SINE / a GM
    soundfont) makes the rendered .mid carry the per-voice dynamic curve as
    its dynamic CC; a `velocity`-mode target (the harpsichord) emits no CC
    and stays byte-identical. The .note and the guards are untouched either
    way -- only the rendered .mid changes, and only where the target asks.

    `note_writer` (a NoteWriter, Phase 2 shell port) is the `.note` engraving
    sink; the default `NOTE_WRITER` reproduces today's engraved bytes exactly,
    and a test passes a `BufferNoteWriter` to capture the serialised text
    without touching disk. `mid_writer` (a MidiWriter) is the `.mid` render
    sink; the default `REAL_MID_WRITER` reproduces today's `.mid`, a test passes
    a `BufferMidiWriter`. The `.mid` sits past the engraving byte-guard, so
    injecting a fake never moves the `.note` bytes. `humaniser` (a Humaniser) is
    the performance pass; the default `REAL_HUMANISER` reproduces today's `.mid`,
    a test passes an `IdentityHumaniser` (base velocity, no shaping). The
    humaniser only touches the `.mid`, never the engraved `.note`.
    """
    brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR,
        affects_dir=AFFECTS_DIR,
        brief=brief_dict,
    )
    tempo: int = tempo_bpm if tempo_bpm is not None else brief.tempo_bpm
    curve: str = resolve_tension_curve(brief_dict=brief_dict, affect=brief.affect)
    # Scoring + the (optional) render mix. The ensemble SUPERSEDES forces (operator
    # ruling 2026-06-26): its planner-facing binding drives the Scoring exactly as
    # forces does (byte-identical .note), while its render-facing EnsembleMix is
    # carried to the writer below. A `forces:` genre or the keyboard default carries
    # no mix (None) -- the corpus render path is unchanged.
    ensemble_mix: EnsembleMix | None = None
    if brief.ensemble is not None:
        binding, ensemble_mix = load_ensemble(
            brief.ensemble, voice_count=brief.voice_count)
        scoring: Scoring = scoring_from_ensemble(binding)
        _assert_profiles_match(ensemble_mix=ensemble_mix, profile=humanise_profile)
    elif brief.forces is not None:
        scoring = scoring_from_forces(brief.forces)
    else:
        scoring = harpsichord_scoring(voice_count=brief.voice_count)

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

    # The Form-axis grammar decides whether a subject pair is generated:
    # the imitative model generates its piece-clean pair (its own pair gate,
    # v1.3 item 11, means every caller sees the subjects the pipeline
    # composes); the figuration model opens cold on figuration with no
    # subject (prelude_probe.md S4, PD-2). Registry dispatch, not a branch.
    model = get_model(brief.composition_model)
    pair: GeneratedSubjectPair | None = model.generate_pair(
        brief=brief, tracer=tracer,
    )

    plan: FormalPlan = formal_planner.plan(
        brief=brief,
        pair=pair,
        scoring=scoring,
        tension_curve=curve,
        total_bars=total_bars,
        tracer=tracer,
    )
    tracer.trace_plan(plan=plan, affect=brief.affect, tempo=tempo)

    bl: Fraction = bar_length(metre=brief.metre)

    all_notes: list[Note] = []

    # --- Render the model's body sections. The imitative model renders its
    # exposition (exordium recipe) + development entries; the figuration
    # model renders its figure-over-bass spans. Both are non-adaptive
    # stamps (they read no prior music), so the shared cadences and the
    # adaptive episodes below render against them afterwards. The final
    # all_notes.sort canonicalises order, so the body/cadence interleaving
    # is not output-bearing -- only that the episodes render last.
    body_notes: list[Note] = model.render_body(
        brief=brief, plan=plan, pair=pair, scoring=scoring,
        bar_length=bl, tracer=tracer,
    )
    all_notes.extend(body_notes)

    # Cadences are deterministic stamps: render them BEFORE the
    # episodes so the seam contract (#0008, OD-E) can hand each
    # episode the adjacent stamps' verticals. The model body (entries /
    # exordium / figuration) is already in all_notes.
    for c in plan.cadences:
        cadence_notes: list[Note] = render_cadence(
            spec=c,
            metre=brief.metre,
            templates_path=CADENCE_TEMPLATES_PATH,
            harmonic_grid=plan.harmonic_grid,
            scoring=scoring,
        )
        all_notes.extend(cadence_notes)
        tracer.trace_render_section(spec=c, notes=cadence_notes, plan=plan)

    sections: list[PieceSection] = _plan_sections(plan=plan)

    # The phrase grid (driver._phrase_bounds): the exact Fraction phrase spans the
    # render-mix lead timeline is resolved over (the performance render's
    # time-varying duck, the most-recent subject entry per phrase).
    phrase_grid: list[tuple[Fraction, Fraction, bool]] = _phrase_bounds(
        sections=sections, total_whole=plan.total_bars * bl,
    )

    # Episodes render in TIME order -- the only adaptive renderer, so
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
            tracer=tracer,
        )
        all_notes.extend(episode_notes)
        tracer.trace_render_section(spec=ep, notes=episode_notes, plan=plan)

    all_notes.sort(key=lambda n: (n.onset, n.voice))
    tracer.trace_render_total(total_notes=len(all_notes))

    # --- Piece-level hard-fault gate (acceptance criterion 2).
    # Hard range = each voice clamped to the compass of the physical
    # instrument it rides (#0074). On a keyboard the two hands share one
    # body, so this is the union of both hands' ranges -- a line crossing
    # into the other hand's territory is ordinary keyboard writing, not a
    # fault (S001). On a consort each voice rides a distinct instrument and
    # gets its own tight compass, closing the consort-collapse hole where
    # the piece-wide union let a soprano voice take a bass-register pitch.
    # The voice-crossing check is scoped on the same body topology (#0103):
    # register inversion is a fault only within one physical body (a
    # keyboard's two hands), idiomatic between a consort's distinct bodies.
    voice_ranges: dict[int, tuple[int, int]] = scoring.voice_compass()
    faults: list[PieceFault] = check_piece(
        notes=all_notes,
        metre=brief.metre,
        sections=sections,
        voice_ranges=voice_ranges,
        harmonic_grid=plan.harmonic_grid,
        voice_bodies=scoring.voice_bodies(),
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
    human_mid_path: Path | None = None
    musicxml_path: Path | None = None
    lilypond_path: Path | None = None
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        # Per-voice GM programs (TV-3): the consort's scored timbre. Computed
        # once and carried into BOTH the rendered .mid and the humanise sidecar
        # so the lab re-render replays the same timbre (#0104), not the
        # harpsichord default. The .note is timbre-agnostic and never sees it.
        programs: dict[int, int] = {
            v: inst.gm_program for v, inst in scoring.assignments.items()
        }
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
        # The .note artifact stays mechanical AND signed (it is the
        # composition); every .mid render SOUNDS the composed ornament signs
        # (operator 2026-07-03: "ensure ornaments make it to the .mid") --
        # the trill expansion is deterministic render realisation (S001).
        performed_notes: list[Note] = realise_ornaments(
            notes=all_notes, grid=plan.harmonic_grid,
        )
        score_events: list[_Event] = [
            _Event(
                onset=n.onset,
                duration=n.duration,
                pitch=n.pitch,
                channel=n.voice,
                velocity=VOICE_VELOCITIES[n.voice],
            )
            for n in performed_notes
        ]
        # Repeats are performance, not composition (A004): the .note stays
        # each-section-once (it is the composition); both rendered .mids
        # sound the model's reprised sections twice (the binary dance's
        # ||: A :||: B :||). No-op for the through-composed models.
        reprises: list[tuple[int, int]] = model.reprise_bars(plan=plan)
        score_events = _expand_reprises(
            events=score_events,
            reprises=reprises,
            bar_length=bl,
        )
        note_path = output_dir / f"{trace_name}.note"
        mid_path = output_dir / f"{trace_name}.mid"
        note_writer.write_note(events=note_events, metre=brief.metre, path=note_path)
        # Publication notation (notation_output.md): the SAME composed score,
        # engraved to MusicXML + LilyPond at the IO edge. Opt-in (the
        # SERENDA_NOTATION=1 knob, or an explicit caller override): the corpus
        # paths and the byte-identity guard are untouched when off.
        engrave: bool = NOTATION_OUTPUT if notation is None else notation
        if engrave:
            musicxml_path, lilypond_path = engrave_score(
                notes=all_notes, grid=plan.harmonic_grid, brief=brief,
                scoring=scoring, total_bars=plan.total_bars, tempo_bpm=tempo,
                out_stem=output_dir / trace_name,
            )
            _logger.info("engraved %s and %s", musicxml_path, lilypond_path)
        # X.mid = the SCORE render (operator 2026-07-03): the engraved surface
        # with its signs sounded, mechanical timing, no performance shaping,
        # no target dialect, no mix -- the truthful playback of the page.
        mid_writer.write_mid(
            events=score_events,
            metre=brief.metre,
            home_key=brief.home_key,
            path=mid_path,
            tempo_bpm=tempo,
            programs=programs,
        )
        # X.human.mid = the PERFORMANCE render: humanised timing/velocity,
        # target dialect (CC curves / keyswitches) and the ensemble mix.
        if humanise_profile is not None:
            sidecar: dict = build_humanise_sidecar(
                notes=performed_notes,
                plan=plan,
                sections=sections,
                bl=bl,
                metre=brief.metre,
                tempo_bpm=tempo,
                spec=humanise_profile,
                home_key=brief.home_key,
                programs=programs,
            )
            # Persist the replay record so the lab can re-humanise at a new
            # intensity without recomposing (listen-loop), then render. The
            # dynamic curve and articulation labels are recomputed from this
            # record per intensity, not stored (they are intensity-dependent).
            (output_dir / f"{trace_name}.humanise.json").write_text(
                json.dumps(sidecar), encoding="utf-8",
            )
            human_events, labels_by_voice = (
                humanise_events_and_labels_from_sidecar(
                    sidecar, brief.humanisation_intensity, humaniser=humaniser,
                )
            )
            # The articulation labels ride the SAME reprise transform so a
            # keyswitch render of a reprising genre keeps its keyswitches on
            # the repeated material.
            human_events = _expand_reprises(
                events=human_events,
                reprises=reprises,
                bar_length=bl,
            )
            labels_by_voice = _expand_reprise_labels(
                labels_by_voice=labels_by_voice,
                reprises=reprises,
                bar_length=bl,
            )
            # Performance-render: a sustained (cc-mode) target gets the
            # per-voice dynamic curve, derived from the FINAL (post-reprise)
            # events; a keyswitch-mode target gets the articulation labels. A
            # velocity+duration target (the keyboard default) and target=None
            # get neither. The curve/labels are recomputed, never statically
            # stored (intensity-dependent).
            render_curves: dict[int, VoiceCurves] | None = _build_render_curves(
                target=target, events=human_events,
                labels_by_voice=labels_by_voice)
            # The render mix (render_mix spec section 4): a keyswitch-target
            # render of a consort reads its articulation/velocity AND its
            # mix-level ride from the ensemble + the LEAD TIMELINE. A keyboard
            # / forces / target=None render carries no mix.
            render_mix: MixPlan | None = None
            if ensemble_mix is not None and human_events:
                render_mix = resolve_mix_plan(
                    ensemble_mix=ensemble_mix,
                    phrase_grid=phrase_grid,
                    entries=plan.entries,
                    bar_length=bl,
                    tempo_bpm=tempo,
                    total=plan.total_bars * bl,
                )
            human_mid_path = output_dir / f"{trace_name}.human.mid"
            mid_writer.write_mid(
                events=human_events,
                metre=brief.metre,
                home_key=brief.home_key,
                path=human_mid_path,
                tempo_bpm=tempo,
                programs=programs,
                target=target,
                curves=render_curves,
                mix=render_mix,
            )
        _logger.info("wrote %s, %s and %s", note_path, mid_path, human_mid_path)

    trace_path: Path | None = tracer.write(output_dir)

    return ComposeResult(
        plan=plan,
        notes=all_notes,
        faults=faults,
        scores=scores,
        note_path=note_path,
        mid_path=mid_path,
        human_mid_path=human_mid_path,
        trace_path=trace_path,
        musicxml_path=musicxml_path,
        lilypond_path=lilypond_path,
    )

