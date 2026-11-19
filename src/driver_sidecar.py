"""Humanisation sidecar build/replay and per-voice render curves for the driver.

Split out of ``driver`` (M008 size). Builds the self-contained JSON sidecar the
humanisation pass replays at any intensity, reads the per-voice program map back,
re-runs the humaniser from a sidecar (events + articulation records), and derives the
writer's per-voice curves for each voice's dialect. ``driver`` re-imports every public
name below so callers resolve them unchanged. Moved out of ``driver`` byte for byte; since
G3d (design S7.4) the replay humanises each voice's LINE only and performs its chord
members as their line notes (`_line_split`, `humanisation.grip_perform`).
"""
import dataclasses
from dataclasses import replace
from fractions import Fraction

from checker.piece_checker import PieceSpan
from common.domain import FormalPlan, Note
from common.domain_metric_grouping import MetricGrouping
from common.domain_formation import Formation
from driver_scoring import HumaniseSpec
from humanisation import HumanisationProfile, load_profile
from humanisation.analysis import PhraseSpan
from humanisation.curve import ControlCurve, build_dynamic_curves
from humanisation.engine import Articulation, Humaniser, REAL_HUMANISER
from humanisation.grip_perform import member_events
from humanisation.target import VoiceCurves
from theory.voice_line import voice_lines, voice_members
from humanisation.voice_profiles import melody_selector
from mix.instrument_mix import InstrumentMix
from exordium.exordium_writer import _Event
from midi.subject_writer import BASE_VELOCITY
from driver_spans import _phrase_bounds


def _humanisation_phrases(
    spans: list[PieceSpan],
    total_whole: Fraction,
) -> list[PhraseSpan]:
    """The humanisation phrase grid: `_phrase_bounds` stamped to float
    PhraseSpans (the humanisation layer is float-keyed). Byte-identical to the
    historic partition -- the bounds are the same, only the float cast moved into
    the shared core."""
    return [
        PhraseSpan(start=float(lo), end=float(hi), is_cadential=cad)
        for lo, hi, cad in _phrase_bounds(spans=spans, total_whole=total_whole)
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
    Matches the humanisation layer's SourceNote protocol. `grip` is the
    `Note.grip` mark (G3d), persisted only where True."""

    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int
    grip: bool = False


def _line_split(
    notes: list[_SidecarNote],
) -> tuple[list[_SidecarNote], list[tuple[_SidecarNote, _SidecarNote]]]:
    """(the LINE notes, in sidecar order; every (chord member, its line note) pair), each voice read by the one
    line rule (`theory.voice_line`: a marked group by its mark, an unmarked group by its lowest member; G3d
    design S7.4). Only the lines are humanised; the members then perform as their line notes
    (`humanisation.grip_perform`). A chordless sidecar is all line, in its own order, so it humanises as before.

    The line rule reads pitch, onset, duration, voice and the mark. The sidecar carries no degree and no line
    reader reads one, so each probe Note carries degree 1 (the `.note` re-read's convention, check_piece_cli)."""
    probes: list[Note] = [Note(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=n.voice, degree=1,
                               grip=n.grip) for n in notes]
    of: dict[int, _SidecarNote] = {id(p): n for p, n in zip(probes, notes)}
    line_at: dict[tuple[int, int], _SidecarNote] = {
        (voice, p.onset.ticks): of[id(p)] for voice, line in voice_lines(notes=probes).items() for p in line}
    pairs: list[tuple[_SidecarNote, _SidecarNote]] = [
        (of[id(m)], line_at[(voice, tick)])
        for voice, groups in voice_members(notes=probes).items() for tick, ms in groups.items() for m in ms]
    member_ids: set[int] = {id(m) for m, _line in pairs}
    return [n for n in notes if id(n) not in member_ids], pairs


def _frac(value: Fraction) -> list[int]:
    return [value.numerator, value.denominator]


def _unfrac(pair: list[int]) -> Fraction:
    return Fraction(int(pair[0]), int(pair[1]))


def _spec_names(spec: str) -> tuple[str, str]:
    """The (instrument, style) of one "instrument/style" humanise spec."""
    instrument, _, style = spec.partition("/")
    assert instrument and style, (
        f"humanise profile must be 'instrument/style', got {spec!r}"
    )
    return instrument, style


def _assert_spec(spec: HumaniseSpec) -> None:
    """A humanise spec is one "instrument/style", or a per-voice tuple naming two or more
    DIFFERENT specs under one style (the single-profile case only travels as the string)."""
    if isinstance(spec, str):
        _spec_names(spec)
        return
    assert len(set(spec)) > 1, (
        f"a per-voice humanise spec must name at least two different profiles, got {spec!r}; "
        f"one profile for every voice travels as one 'instrument/style' string"
    )
    assert len({_spec_names(s)[1] for s in spec}) == 1, (
        f"per-voice humanise spec {spec!r} mixes styles; the style is the piece's, one for "
        f"every voice"
    )


def _sidecar_profile(raw: object) -> HumanisationProfile | dict[int, HumanisationProfile]:
    """The profile a sidecar's "profile" names: one for every voice (a string), or one per
    voice (a list, index-ordered)."""
    if isinstance(raw, str):
        instrument, style = _spec_names(raw)
        return load_profile(instrument=instrument, style=style)
    assert isinstance(raw, list), (
        f"sidecar profile must be an 'instrument/style' string or a per-voice list, got {raw!r}"
    )
    specs: tuple[str, ...] = tuple(str(s) for s in raw)
    _assert_spec(specs)
    return {
        voice: load_profile(instrument=_spec_names(s)[0], style=_spec_names(s)[1])
        for voice, s in enumerate(specs)
    }


def build_humanise_sidecar(
    notes: list[Note],
    plan: FormalPlan,
    spans: list[PieceSpan],
    bl: Fraction,
    metre: tuple[int, int],
    tempo_bpm: int,
    spec: HumaniseSpec,
    home_key: str,
    programs: dict[int, int],
) -> dict:
    """A self-contained, JSON-serialisable record of everything the
    humanisation pass needs to replay at *any* intensity: the mechanical
    notes plus the plan-derived phrase / thematic structure. Persisted
    next to a run so the lab can re-humanise (and re-render) on an
    intensity change without recomposing.

    `spec` is "instrument/style" (e.g. "harpsichord/baroque"), or -- for a consort of
    different instruments -- one such spec per voice, index-ordered, persisted as a list.
    `programs` maps voice -> GM program; persisted (JSON-string keys) so the
    re-render carries each voice's scored timbre instead of defaulting to the
    harpsichord (#0104). Read back with `programs_from_sidecar`."""
    _assert_spec(spec)
    total_whole: Fraction = plan.total_bars * bl
    voices: set[int] = {n.voice for n in notes}
    phrases = _humanisation_phrases(spans=spans, total_whole=total_whole)
    return {
        "profile": spec if isinstance(spec, str) else list(spec),
        "metre": list(metre),
        "tempo_bpm": tempo_bpm,
        "bar_length": _frac(bl),
        "home_key": home_key,
        "base_velocity": {str(v): BASE_VELOCITY for v in sorted(voices)},
        "programs": {str(v): int(p) for v, p in programs.items()},
        "phrases": [[p.start, p.end, p.is_cadential] for p in phrases],
        "thematic_spans": [
            [a, b] for a, b in _thematic_spans(plan=plan, bl=bl)
        ],
        # A grip tone (`Note.grip`, G3d) is persisted as "grip": true; the key is absent on every other note, so
        # a chordless or legacy sidecar is unchanged and reads as unmarked.
        **({"metric_groupings": [
            {"start": _frac(g.start), "end": _frac(g.end),
             "group_starts": [_frac(at) for at in g.group_starts], "parts": list(g.parts),
             "detached_gate": _frac(g.detached_gate)}
            for g in plan.metric_groupings
        ]} if plan.metric_groupings else {}),
        "notes": [
            {"pitch": n.pitch, "onset": _frac(n.onset),
             "duration": _frac(n.duration), "voice": n.voice, **({"grip": True} if n.grip else {})}
            for n in notes
        ],
    }


def programs_from_sidecar(sidecar: dict) -> dict[int, int]:
    """The per-voice GM program map persisted by `build_humanise_sidecar`,
    with its JSON-string keys coerced back to int voice indices (#0104). A
    sidecar that predates the field is refused: a re-render takes no default
    program (nvoice_parts.md S9.3) -- re-compose the piece to re-render it."""
    raw = sidecar.get("programs")
    assert isinstance(raw, dict), (
        "this humanise sidecar carries no `programs` map (it predates the field); a re-render takes "
        "no default program -- re-compose the piece")
    return {int(v): int(p) for v, p in raw.items()}


def _apply_metric_groupings(notes: list[_SidecarNote], groupings: list[dict]) -> list[_SidecarNote]:
    """Articulate performance notes from their composed attack positions, before timing shifts."""
    for row in groupings:
        grouping = MetricGrouping(
            start=_unfrac(row["start"]), end=_unfrac(row["end"]),
            group_starts=tuple(_unfrac(at) for at in row["group_starts"]), parts=tuple(row["parts"]),
            detached_gate=_unfrac(row["detached_gate"]),
        )
        notes = [
            replace(n, duration=n.duration * grouping.detached_gate)
            if n.voice in grouping.parts and grouping.start <= n.onset < grouping.end
            and n.onset not in grouping.group_starts else n
            for n in notes
        ]
    return notes


def humanise_events_and_articulation_from_sidecar(
    sidecar: dict, intensity: float,
    *,
    formation: Formation,
    humaniser: Humaniser = REAL_HUMANISER,
) -> tuple[list[_Event], Articulation]:
    """Re-run the humanisation pass from a persisted sidecar at the given
    intensity, producing MIDI events AND the per-voice articulation records
    (perf-render P3, `humanisation.target.NoteArticulation` keyed by humanised onset
    tick: label, shaping, whether a written rest follows). Shared by compose
    (fresh sidecar) and the lab's intensity slider (stored sidecar) -- one code
    path, so the slider hears exactly what compose would render at that value.
    The records (and, in compose, the dynamic curve) are recomputed here rather
    than stored in the sidecar JSON, because they depend on the replay
    intensity -- a statically stored curve would be wrong at any other slider
    position. A per-voice "profile" humanises each voice through its own instrument.
    The part that sings is the style's `melody:` selector resolved on *formation*, the
    piece's (docs/Tier3_Design/nvoice_parts.md S8.1; the parts core's K9b): the sidecar
    records the performance, the formation who plays it.

    Only each voice's LINE is humanised (`_line_split`, the line rule); every chord member
    then performs as its line note -- its onset, duration and velocity, its own pitch
    (`humanisation.grip_perform`; G3d design S7.4). A chordless sidecar is all line."""
    assert isinstance(formation, Formation), (
        f"the humanise replay resolves the melody part on the piece's formation, got {formation!r}; "
        f"pass the scoring's formation (a scoring built by `scoring_from_formation` carries one)")
    profile: HumanisationProfile | dict[int, HumanisationProfile] = _sidecar_profile(
        sidecar["profile"])
    assert all(d.get("grip", True) is True for d in sidecar["notes"]), (
        "a sidecar note carries a \"grip\" key that is not true: `build_humanise_sidecar` writes the key only on a "
        "grip tone, as true -- this sidecar was not written by it")
    notes: list[_SidecarNote] = [
        _SidecarNote(
            pitch=int(d["pitch"]), onset=_unfrac(d["onset"]),
            duration=_unfrac(d["duration"]), voice=int(d["voice"]), grip="grip" in d,
        )
        for d in sidecar["notes"]
    ]
    # The LINES are humanised; each chord member then performs as its line note (G3d design S7.4).
    lines, members = _line_split(_apply_metric_groupings(notes, sidecar.get("metric_groupings", [])))
    base_velocity: dict[int, int] = {
        int(k): int(v) for k, v in sidecar["base_velocity"].items()
    }
    phrases = [
        PhraseSpan(start=float(p[0]), end=float(p[1]), is_cadential=bool(p[2]))
        for p in sidecar["phrases"]
    ]
    thematic = [(float(a), float(b)) for a, b in sidecar["thematic_spans"]]
    performed, articulation = humaniser.humanise_with_articulation(
        notes=lines,
        base_velocity=base_velocity,
        profile=profile,
        metre=tuple(sidecar["metre"]),
        tempo_bpm=int(sidecar["tempo_bpm"]),
        bar_length=_unfrac(sidecar["bar_length"]),
        phrases=phrases,
        thematic_spans=thematic,
        intensity=intensity,
        melody=formation.select(melody_selector(profile)),
    )
    events: list[_Event] = [
        _Event(
            onset=p.onset, duration=p.duration, pitch=p.pitch,
            channel=p.voice, velocity=p.velocity,
        )
        for p in [*performed, *member_events(performed=performed, lines=lines, members=members)]
    ]
    return events, articulation


def humanise_events_from_sidecar(
    sidecar: dict, intensity: float,
    *,
    formation: Formation,
    humaniser: Humaniser = REAL_HUMANISER,
) -> list[_Event]:
    """The events-only sidecar replay (back-compat for the lab and tests). See
    `humanise_events_and_articulation_from_sidecar`."""
    events, _articulation = humanise_events_and_articulation_from_sidecar(
        sidecar=sidecar, intensity=intensity, formation=formation, humaniser=humaniser)
    return events


def _build_render_curves(
    dialects: tuple[InstrumentMix, ...] | None,
    events: list[_Event],
    articulation_by_voice: Articulation,
) -> dict[int, VoiceCurves] | None:
    """The per-voice curves and articulation records the writer reads (perf-render P2/P3).
    The records are carried on EVERY path: they drive the per-instrument played length (the
    mix `fill` x the note's shaping, the lead-duck velocity) whenever a consort mix is present,
    and that is a note-length change, not a keyswitch (operator 2026-07-09), so a
    velocity/duration dialect gets them too. The dynamic curve is built only for a voice whose
    dialect -- its instrument mix's target, one per voice in *dialects* -- carries loudness on a CC
    (a curve is per voice, so the others' are unmoved); the keyswitch ARMING is gated on each
    voice's dialect in the channel-track builder. `None` only when there is nothing to carry -- no
    records and no dynamic -- which is the bare keyboard corpus path (no consort, byte-identical).

    All or nothing: the records name EVERY voice that sounds, or none (`IdentityHumaniser`, the
    explicit absence). A humaniser that dropped one voice's records would otherwise leave that
    voice silently unphrased and unarmed."""
    sounding: set[int] = {e.channel for e in events}
    assert not articulation_by_voice or set(articulation_by_voice) == sounding, (
        f"the performance carries articulation records for voices {sorted(articulation_by_voice)} but voices "
        f"{sorted(sounding)} sound: a humaniser returns a record for every note it plays, or none at all")
    cc_voices: set[int] = {v for v, m in enumerate(dialects or ()) if m.target.dynamic_mode == "cc"}
    dynamic: dict[int, ControlCurve] = (
        {v: c for v, c in build_dynamic_curves(events).items() if v in cc_voices} if cc_voices else {})
    voices: set[int] = set(dynamic) | set(articulation_by_voice)
    if not voices:
        return None
    return {
        voice: VoiceCurves(
            dynamic=dynamic.get(voice),
            articulation=articulation_by_voice.get(voice, {}),
        )
        for voice in voices
    }
