"""ReaperHost: the machine adapter for driving REAPER to audio (render_mix spec
section 3). The ONE machine-specific descriptor -- the executable, the headless
render conventions, and the map from a rendered timbre (a `mix` stem) to the saved
REAPER project that holds that instrument's OPAQUE plugin state (the SINE/sampler
`<FXCHAIN>` base64, which data can never author -- a permanent human step, design
section 8.2).

A006 (ports/adapters): this is the infrastructure the DOMAIN must not import. The
composition pipeline (driver/compose) never imports it; only the `reaper_render`
tool does, at render time. Defensive against faulty external YAML (CLAUDE.md
Coding). File-existence is validated at RENDER time, not load time -- the
descriptor may be authored on another machine (section 3.1), so the loader checks
only structure/ranges; `reaper_render` checks the paths exist before it renders.

See docs/Tier3_Design/render_mix_model.md section 2 and
docs/Tier4_Specs/render_mix.md section 3.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from common.constants import KEY_PC, _ROOT

_REAPER_YAML: Path = _ROOT / "reaper.yaml"

_DEFAULT_LAUNCH_FLAGS: tuple[str, ...] = ("-newinst", "-nosplash")
_DEFAULT_RENDER_VERB: str = "-renderproject"
_DEFAULT_MIDI_PPQ: int = 480
_DEFAULT_TAIL_MS: int = 1500
_DEFAULT_RENDER_FORMAT: str = "flac24"
# FLAC is the project's render standard (2026-07-08; WAV was dropped then). Its BIT DEPTH is
# set here, not inherited: every fx_source .rpp was saved with a 16-bit FLAC <RENDER_CFG>,
# and a render that quiet (raw peaks near -19 dBFS), then raised ~10 dB by the loudness
# normalise, lifts the 16-bit noise floor with it. Operator 2026-09-16: "render 24bit".
# reaper_render writes the chosen format into every generated project, overriding the
# fx_source's own; the former `inherit` / `flac` values are refused.
_RENDER_FORMAT_BITS: dict[str, int] = {"flac16": 16, "flac24": 24}
_VALID_RENDER_FORMATS: frozenset[str] = frozenset(_RENDER_FORMAT_BITS)


@dataclass(frozen=True)
class TuningSpec:
    """The temperament every render is played in (``reaper.yaml`` ``tuning:``, finding #0366).

    ``scale`` is a Scala ``.scl`` (repo-relative, or absolute), ``tonic`` the pitch class its
    ``1/1`` sits on, and ``bend_range_cents`` the span the patches' pitch wheel bends over -- the
    SFZ default +/-200 unless a patch overrides it, which the render refuses. REQUIRED, with no
    default: the temperament used to live only inside each fx_source's Sforzando microtuning,
    which never reached the audio, and nothing noticed for six weeks. The render applies it as a
    per-note pitch bend (``publisher.temperament``); the host's fx_sources keep the reference
    pitch, which Sforzando does apply. ``reference_hz`` DECLARES that pitch (A4 = 415): the render
    cannot set it, but a consort's temperament certificate measures it on the probe's audio and
    refuses a voice sounding another pitch standard (#0412) -- nothing checked it before."""

    scale: str
    tonic: str
    bend_range_cents: float
    reference_hz: float

    def __post_init__(self) -> None:
        assert isinstance(self.scale, str) and self.scale.endswith(".scl"), (
            f"reaper.yaml: tuning.scale must name a Scala .scl temperament, got {self.scale!r}. "
            f"It is the audition listening condition (Werckmeister III); without it every render "
            f"is silently equal-tempered (#0366). Use 'data/tuning/werck3.scl'."
        )
        assert self.tonic in KEY_PC, (
            f"reaper.yaml: tuning.tonic {self.tonic!r} is not a pitch name; use one of "
            f"{sorted(KEY_PC)} (Werckmeister III is centred on C)"
        )
        assert self.bend_range_cents > 0, (
            f"reaper.yaml: tuning.bend_range_cents must be positive, got {self.bend_range_cents} "
            f"(the SFZ default pitch-wheel span is 200)"
        )
        assert self.reference_hz > 0, (
            f"reaper.yaml: tuning.reference_hz must be the positive A4 frequency every fx_source "
            f"is set to, got {self.reference_hz} (the audition condition is 415)"
        )

    def scale_path(self) -> Path:
        """The scale file, repo-relative resolved against the repo root like every host path."""
        path: Path = Path(self.scale)
        return path if path.is_absolute() else _ROOT / path


@dataclass(frozen=True)
class ReaperHost:
    """The REAPER host descriptor (spec section 3). ``fx_sources`` maps a rendered
    timbre -- a ``mix`` stem, e.g. ``flute_concert`` -- to the saved ``.rpp`` whose
    track carries that instrument's opaque FX state; the generator clones it as the
    per-voice base track (section 5.5). ``reverb_bus`` is the saved aux ``.rpp``
    (ReaVerb + IR + pre-delay + EQ) -- the DEFAULT room, used when a consort names no
    room; ``None`` disables reverb (section 5.4). ``reverb_rooms`` maps a logical room
    NAME (a consort's ``reverb_room:``) to its committed bus ``.rpp`` -- the per-consort
    room SELECTION (finding 0323): the organ consort names ``organ`` -> the Lady Chapel
    bus; everything else omits the field and gets ``reverb_bus`` (St Margaret's). Only
    the SELECTION of which saved bus to clone is per-consort; the single-bus invariant
    (exactly one aux with sends, section 5.4) is unaffected, and each room's absolute IR
    path stays machine-specific and baked in its ``.rpp``. ``tuning`` is the temperament
    every render is played in (``TuningSpec``)."""

    executable: str
    launch_flags: tuple[str, ...]
    render_verb: str
    channel_per_voice: bool
    midi_ppq: int
    tail_ms: int
    render_format: str
    tuning: TuningSpec
    fx_sources: dict[str, str]
    reverb_bus: str | None
    reverb_rooms: dict[str, str]

    def __post_init__(self) -> None:
        assert isinstance(self.executable, str) and self.executable, (
            f"reaper.yaml: executable must be a non-empty path, got "
            f"{self.executable!r}"
        )
        assert self.render_format in _VALID_RENDER_FORMATS, (
            f"reaper.yaml: render_format {self.render_format!r} is not one of "
            f"{sorted(_VALID_RENDER_FORMATS)} (the FLAC bit depth every render is written at; "
            f"'inherit' was retired 2026-09-16 -- the fx_sources' saved setting is 16-bit)"
        )
        assert isinstance(self.midi_ppq, int) and self.midi_ppq > 0, (
            f"reaper.yaml: midi_ppq {self.midi_ppq} must be a positive int"
        )
        assert isinstance(self.tail_ms, int) and self.tail_ms >= 0, (
            f"reaper.yaml: tail_ms {self.tail_ms} must be a non-negative int"
        )
        assert isinstance(self.fx_sources, dict) and self.fx_sources, (
            f"reaper.yaml: fx_sources must be a non-empty mapping of mix-stem -> "
            f".rpp path"
        )
        for stem, rpp in self.fx_sources.items():
            assert isinstance(stem, str) and isinstance(rpp, str) and rpp, (
                f"reaper.yaml: fx_sources[{stem!r}] must be a path string, got "
                f"{rpp!r}"
            )
        assert self.reverb_bus is None or (
            isinstance(self.reverb_bus, str) and self.reverb_bus
        ), f"reaper.yaml: reverb_bus must be a path string or null, got {self.reverb_bus!r}"
        assert isinstance(self.reverb_rooms, dict), (
            f"reaper.yaml: reverb_rooms must be a mapping of room-name -> .rpp path, "
            f"got {type(self.reverb_rooms).__name__}"
        )
        for room, rpp in self.reverb_rooms.items():
            assert isinstance(room, str) and isinstance(rpp, str) and rpp, (
                f"reaper.yaml: reverb_rooms[{room!r}] must be a path string, got "
                f"{rpp!r}"
            )

    def render_bits(self) -> int:
        """The FLAC bit depth every generated project renders at (``render_format``)."""
        return _RENDER_FORMAT_BITS[self.render_format]

    def reverb_room_for(self, room: str | None) -> str | None:
        """The saved bus ``.rpp`` for a consort's ``reverb_room`` (finding 0323).
        ``None`` (the consort names no room) resolves to ``reverb_bus`` -- the DEFAULT
        room (St Margaret's chamber), which may itself be ``None`` (reverb disabled).
        A named room resolves through ``reverb_rooms`` and throws if unregistered,
        naming the room and listing what is available (the render cannot invent a
        room the host has no bus for)."""
        if room is None:
            return self.reverb_bus
        rpp: str | None = self.reverb_rooms.get(room)
        assert rpp is not None, (
            f"reaper.yaml: no reverb_rooms entry for {room!r}, named by a consort's "
            f"reverb_room; add the saved bus .rpp for that room, or drop the "
            f"reverb_room. Available rooms: {sorted(self.reverb_rooms)}"
        )
        return rpp

    def fx_source_for(self, mix_stem: str, consort_name: str) -> str:
        """The saved ``.rpp`` whose track is the base for a voice playing
        ``mix_stem`` (section 5.5). A mix with no ``fx_sources`` entry throws naming
        it and the consort (the host cannot realise that voice -- section 3.1)."""
        rpp: str | None = self.fx_sources.get(mix_stem)
        assert rpp is not None, (
            f"reaper.yaml: no fx_sources entry for {mix_stem!r}, named by consort "
            f"{consort_name!r}; add the saved .rpp for that instrument (the "
            f"generator needs its opaque plugin state to render that voice)"
        )
        return rpp


def build_reaper_host(data: dict) -> ReaperHost:
    """Parse the descriptor form into a validated ``ReaperHost``. Defaults are
    applied here (section 3); the invariants are on ``__post_init__``."""
    assert isinstance(data, dict), (
        f"reaper.yaml: the top level must be a mapping, got {type(data).__name__}"
    )
    flags_raw: Any = data.get("launch_flags", list(_DEFAULT_LAUNCH_FLAGS))
    assert isinstance(flags_raw, list) and all(
        isinstance(f, str) for f in flags_raw
    ), f"reaper.yaml: launch_flags must be a list of strings, got {flags_raw!r}"
    fx_raw: Any = data.get("fx_sources", {})
    assert isinstance(fx_raw, dict), (
        f"reaper.yaml: fx_sources must be a mapping, got {type(fx_raw).__name__}"
    )
    tuning_raw: Any = data.get("tuning")
    assert isinstance(tuning_raw, dict), (
        "reaper.yaml: `tuning:` is required -- a mapping {scale, tonic, bend_range_cents, "
        "reference_hz} naming the temperament and pitch every render is played in. Without it a "
        "render is silently equal-tempered (#0366). Add: tuning: {scale: data/tuning/werck3.scl, "
        "tonic: C, bend_range_cents: 200, reference_hz: 415}"
    )
    rooms_raw: Any = data.get("reverb_rooms", {})
    assert isinstance(rooms_raw, dict), (
        f"reaper.yaml: reverb_rooms must be a mapping, got {type(rooms_raw).__name__}"
    )
    return ReaperHost(
        executable=str(data.get("executable", "")),
        launch_flags=tuple(flags_raw),
        render_verb=str(data.get("render_verb", _DEFAULT_RENDER_VERB)),
        channel_per_voice=bool(data.get("channel_per_voice", True)),
        midi_ppq=int(data.get("midi_ppq", _DEFAULT_MIDI_PPQ)),
        tail_ms=int(data.get("tail_ms", _DEFAULT_TAIL_MS)),
        render_format=str(data.get("render_format", _DEFAULT_RENDER_FORMAT)),
        tuning=TuningSpec(
            scale=str(tuning_raw.get("scale", "")), tonic=str(tuning_raw.get("tonic", "")),
            bend_range_cents=float(tuning_raw.get("bend_range_cents", 0)),
            reference_hz=float(tuning_raw.get("reference_hz", 0))),
        fx_sources={str(k): str(v) for k, v in fx_raw.items()},
        reverb_bus=(
            None if data.get("reverb_bus") is None else str(data["reverb_bus"])
        ),
        reverb_rooms={str(k): str(v) for k, v in rooms_raw.items()},
    )


def load_reaper_host(path: Path = _REAPER_YAML) -> ReaperHost:
    """Load and validate ``reaper.yaml`` (defaults to the repo root). Structure and
    ranges only -- file existence is the render-time check (section 3.1)."""
    assert path.exists(), (
        f"reaper.yaml not found at {path}; the REAPER host adapter needs it (copy "
        f"the example and set your machine's executable + fx_sources paths)"
    )
    with path.open(encoding="utf-8") as handle:
        loaded: Any = yaml.safe_load(handle)
    assert isinstance(loaded, dict), (
        f"{path}: expected a YAML mapping at the top level, got "
        f"{type(loaded).__name__}"
    )
    return build_reaper_host(loaded)
