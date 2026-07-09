"""Humanisation sidecar build/replay and per-voice render curves for the driver.

Split out of ``driver`` (M008 size). Builds the self-contained JSON sidecar the
humanisation pass replays at any intensity, reads the per-voice program map back,
re-runs the humaniser from a sidecar (events + articulation labels), and derives the
writer's per-voice curves for a render target. ``driver`` re-imports every public
name below so callers resolve them unchanged. Pure move: the bodies are byte-for-byte
the historic ``driver`` definitions.
"""
import dataclasses
from fractions import Fraction

from checker.piece_checker import PieceSection
from common.domain import FormalPlan, Note
from humanisation import load_profile
from humanisation.analysis import PhraseSpan
from humanisation.curve import ControlCurve, build_dynamic_curves
from humanisation.engine import Humaniser, REAL_HUMANISER
from humanisation.target import RenderTarget, VoiceCurves
from exordium.exordium_writer import _Event
from subject_generator.subject_writer import VOICE_VELOCITIES
from driver_sections import _phrase_bounds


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
    """The per-voice curves/labels the writer reads (perf-render P2/P3). The
    articulation LABELS are carried on EVERY path: they drive the per-instrument
    played-length (the mix `fill` / lead-duck velocity) whenever an ensemble mix is
    present, and that is a note-length change, not a keyswitch (operator
    2026-07-09), so the Sforzando velocity/duration audition path gets them too. The
    dynamic CC is built only for a cc-mode target; the keyswitch ARMING stays gated
    on the keyswitch target in the channel-track builder. `None` only when there is
    nothing to carry -- no labels and no dynamic -- which is the bare keyboard
    corpus path (no ensemble, byte-identical)."""
    want_cc: bool = target is not None and target.dynamic_mode == "cc"
    dynamic: dict[int, ControlCurve] = (
        build_dynamic_curves(events) if want_cc else {})
    voices: set[int] = set(dynamic) | set(labels_by_voice)
    if not voices:
        return None
    return {
        voice: VoiceCurves(
            dynamic=dynamic.get(voice),
            articulation=labels_by_voice.get(voice, {}),
        )
        for voice in voices
    }
